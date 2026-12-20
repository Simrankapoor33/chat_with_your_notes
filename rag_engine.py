import os
import glob
import shutil
from typing import List, Tuple, Optional

from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

load_dotenv()


class RAGEngine:
    def __init__(
        self,
        notes_dir: str = "notes",
        index_path: str = "vector_index",
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        top_k: int = 4,
        min_similarity: float = 0.25,
    ):
        self.notes_dir = notes_dir
        self.index_path = index_path
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.top_k = top_k
        self.min_similarity = min_similarity

        self.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
        self.vectorstore = None
        self._load_or_build_index()

    def _load_file(self, path: str) -> List[Document]:
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext in (".txt", ".md"):
                docs = TextLoader(path, encoding="utf-8").load()
                for d in docs:
                    d.metadata["page"] = 1
                return docs
            if ext == ".pdf":
                docs = PyPDFLoader(path).load()
                for d in docs:
                    raw_page = d.metadata.get("page", 0)
                    d.metadata["page"] = int(raw_page) + 1
                return docs
        except Exception as exc:
            print(f"Warning: could not load {path}: {exc}")
        return []

    def _load_documents(self) -> List[Document]:
        documents = []
        if not os.path.isdir(self.notes_dir):
            return documents

        for path in glob.glob(os.path.join(self.notes_dir, "**", "*"), recursive=True):
            if os.path.isfile(path):
                documents.extend(self._load_file(path))
        return documents

    def _chunk_documents(self, documents: List[Document]) -> List[Document]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
        )
        return splitter.split_documents(documents)

    def _load_or_build_index(self):
        if os.path.isdir(self.index_path):
            try:
                self.vectorstore = FAISS.load_local(
                    self.index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True,
                )
                return
            except Exception as exc:
                print(f"Warning: failed to load existing index ({exc}); rebuilding...")

        documents = self._load_documents()
        if not documents:
            self.vectorstore = None
            return

        chunks = self._chunk_documents(documents)
        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        self.vectorstore.save_local(self.index_path)

    def list_documents(self) -> List[dict]:
        docs = []
        if not os.path.isdir(self.notes_dir):
            return docs
        for path in glob.glob(os.path.join(self.notes_dir, "**", "*"), recursive=True):
            if os.path.isfile(path):
                size = os.path.getsize(path)
                docs.append({
                    "name": os.path.basename(path),
                    "path": path,
                    "ext": os.path.splitext(path)[1].lower(),
                    "size": size,
                })
        return docs

    def get_document_path(self, name: str) -> Optional[str]:
        path = os.path.join(self.notes_dir, name)
        return path if os.path.isfile(path) else None

    def delete_document(self, name: str) -> bool:
        path = os.path.join(self.notes_dir, name)
        if os.path.isfile(path):
            os.remove(path)
            if os.path.isdir(self.index_path):
                shutil.rmtree(self.index_path)
            self._load_or_build_index()
            return True
        return False

    def get_document_pages(self, name: str) -> List[Tuple[int, str]]:
        path = os.path.join(self.notes_dir, name)
        if not os.path.isfile(path):
            return []
        docs = self._load_file(path)
        pages = []
        for doc in docs:
            page = int(doc.metadata.get("page", 1))
            pages.append((page, doc.page_content))
        pages.sort(key=lambda x: x[0])
        if not pages:
            pages = [(1, "\n".join(d.page_content for d in docs))]
        return pages

    def count_chunks(self) -> int:
        if self.vectorstore is None:
            return 0
        try:
            return self.vectorstore.index.ntotal
        except Exception:
            return 0

    def add_notes(self, file_paths: List[str]):
        documents = []
        for path in file_paths:
            documents.extend(self._load_file(path))

        if not documents:
            return

        chunks = self._chunk_documents(documents)
        if self.vectorstore is None:
            self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        else:
            self.vectorstore.add_documents(chunks)
        self.vectorstore.save_local(self.index_path)

    def retrieve(
        self, question: str, allowed_docs: Optional[List[str]] = None
    ) -> List[Tuple[Document, float]]:
        if self.vectorstore is None:
            return []
        if allowed_docs is not None and len(allowed_docs) == 0:
            return []

        raw_results = self.vectorstore.similarity_search_with_score(
            question, k=self.top_k * 3
        )
        allowed_set = set(allowed_docs) if allowed_docs is not None else None

        filtered = []
        for doc, l2_score in raw_results:
            if allowed_set is not None:
                if os.path.basename(doc.metadata.get("source", "")) not in allowed_set:
                    continue

            # Convert FAISS squared L2 distance (unit vectors) to cosine similarity
            similarity = max(0.0, 1.0 - (float(l2_score) / 2.0))
            if similarity >= self.min_similarity:
                filtered.append((doc, similarity))

            if len(filtered) >= self.top_k:
                break

        return filtered

    def generate(self, question: str, context_docs: List[Document]) -> str:
        context = "\n\n".join(doc.page_content for doc in context_docs)

        api_key = os.getenv("LLM_API_KEY")
        if api_key:
            from openai import OpenAI

            client = OpenAI(
                api_key=api_key,
                base_url=os.getenv("LLM_BASE_URL"),
            )
            system_prompt = (
                "You are a helpful assistant that answers questions using ONLY the "
                "provided context from the user's notes. If the answer is not in the "
                "context, say 'Not found in your documents.' Do not make up information."
            )
            user_prompt = (
                f"Context:\n{context}\n\n---\n\nQuestion: {question}\n\nAnswer:"
            )
            response = client.chat.completions.create(
                model=os.getenv("LLM_MODEL"),
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.2,
            )
            return response.choices[0].message.content.strip()

        return (
            f"Based on the provided notes, here is the relevant context:\n\n{context}\n\n"
            f"(Set LLM_API_KEY in .env to get a generated answer.)"
        )

    def ask(self, question: str, allowed_docs: Optional[List[str]] = None) -> dict:
        retrieved = self.retrieve(question, allowed_docs=allowed_docs)

        # Hallucination guardrail: skip LLM call if no chunk meets similarity threshold
        if not retrieved:
            return {
                "question": question,
                "answer": "Not found in your documents.",
                "sources": [],
            }

        docs = [doc for doc, _ in retrieved]
        answer = self.generate(question, docs)
        return {
            "question": question,
            "answer": answer,
            "sources": [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": round(float(sim), 3),
                }
                for doc, sim in retrieved
            ],
        }
