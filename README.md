# 📄 Chat with PDFs — Citations (RAG Workspace)

A split-screen Retrieval-Augmented Generation (RAG) workspace built with **Streamlit**, **FAISS**, **Sentence Transformers**, and **PyMuPDF**. Upload your PDF, Markdown, or Text notes, ask natural language questions, and jump directly to highlighted source passages using clickable citation pills.

---

## 🎥 Demo

<!-- 
  HOW TO ADD YOUR VIDEO ON GITHUB:
  1. Open your repository's README.md in the GitHub editor.
  2. Drag and drop your .mp4 / .mov video file directly into the editor below.
  3. GitHub will automatically upload it and generate a link that renders as an inline video player!
  (Alternatively, if you host the video in your repo, replace the line below with a link or GIF.)
-->

https://github.com/user-attachments/assets/your-video-link-here

> *Tip: Once you drag and drop your video into GitHub's README editor, delete the placeholder URL above and keep the link GitHub generates.*

---

## ✨ Features

- **Multi-Format Knowledge Base:** Upload and index `.pdf`, `.md`, and `.txt` files from the sidebar.
- **Selective Context:** Use checkboxes next to indexed documents to control which files are included in vector search.
- **Clickable Citations (`[S#] p. X`):** Every answer includes interactive citation pills showing the source document, page number, and cosine similarity score.
- **Automatic Highlighting:** Clicking a citation jumps the left-hand Document Preview directly to the referenced page and highlights the exact passage (using PyMuPDF annotations for PDFs and styled inline highlights for `.md`/`.txt`).
- **Blueprint Dark UI:** Custom Midnight Indigo, Coral, and Periwinkle split-screen aesthetic designed for focused reading and Q&A.

---

## 🛠️ Tech Stack

- **Frontend / App Framework:** [Streamlit](https://streamlit.io/)
- **PDF Rendering & Highlighting:** [PyMuPDF (`fitz`)](https://pymupdf.readthedocs.io/)
- **Embeddings:** `all-MiniLM-L6-v2`
- **Vector Store:** [FAISS](https://github.com/facebookresearch/faiss) (cosine similarity search)

---

## 📂 Project Structure

```text
.
├── app.py              # Streamlit split-screen UI & PDF highlighter
├── rag_engine.py       # Chunking, embeddings, FAISS indexing & retrieval logic
├── notes/              # Auto-created directory storing uploaded documents
├── requirements.txt    # Python dependencies
├── .env                # Environment variables (e.g., LLM_API_KEY)
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
*(Core packages required for the UI: `streamlit`, `pymupdf`, `faiss-cpu`, `sentence-transformers`.)*

### 3. Configure Environment Variables (Optional)
Create a `.env` file in the root directory to enable LLM-generated answers:
```env
LLM_API_KEY=your_api_key_here
```

### 4. Run the Application
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## 📖 How to Use

1. **Upload:** Use the **Knowledge Base** sidebar to select one or more `.pdf`, `.md`, or `.txt` files.
2. **Process & Index:** Click **Process & Index** to chunk and embed your files into FAISS.
3. **Ask Questions:** Type your question in the bottom chat input bar.
4. **Verify Citations:** Click any `[S1] p. X` pill under an answer to jump straight to that page and view the highlighted text in the preview panel.