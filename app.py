import html
import os
import fitz  # PyMuPDF
import streamlit as st

from rag_engine import RAGEngine

st.set_page_config(
    page_title="Chat with PDFs — Citations",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

NOTES_DIR = "notes"
os.makedirs(NOTES_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# CSS — Balwan Singh RAG Blueprint Aesthetic (Midnight Indigo + Coral + Periwinkle)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    header[data-testid="stHeader"], footer, #MainMenu { visibility: hidden; }

    :root {
        --bg: #11111B;
        --surface: #1B1B29;
        --surface-deep: #141420;
        --bubble-user: #26263A;
        --border: #2E2E42;
        --border-accent: #6B6D9E;
        --coral: #E88B84;
        --coral-badge: #E87A72;
        --periwinkle: #8E8DF5;
        --gold: #F3C98B;
        --text: #F4F4F8;
        --muted: #9395B0;
    }

    html, body, .stApp {
        font-family: 'Inter', sans-serif;
        color: var(--text);
        background-color: var(--bg);
        background-image:
            radial-gradient(circle at 88% 12%, rgba(232, 139, 132, 0.12), transparent 36%),
            radial-gradient(circle at 10% 85%, rgba(142, 141, 245, 0.12), transparent 38%),
            linear-gradient(rgba(255, 255, 255, 0.025) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255, 255, 255, 0.025) 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 40px 40px, 40px 40px;
    }

    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 4.5rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
        max-width: 1380px;
    }

    [data-testid="stSidebar"] {
        background-color: var(--surface-deep);
        border-right: 1px solid var(--border);
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: var(--surface);
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.35);
    }

    .bp-header {
        margin-bottom: 14px;
    }
    .bp-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        border: 1px solid var(--periwinkle);
        color: var(--periwinkle);
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.3px;
        margin-bottom: 6px;
    }
    .bp-title {
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: -0.6px;
        line-height: 1.15;
        margin: 0;
        color: var(--text);
    }
    .bp-title span {
        color: var(--coral);
    }
    .bp-sub {
        font-size: 0.85rem;
        color: var(--muted);
        margin-top: 4px;
    }

    .mac-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 10px;
        margin-bottom: 12px;
        border-bottom: 1px solid var(--border);
    }
    .mac-dots {
        display: flex;
        gap: 7px;
        align-items: center;
    }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
    .dot-coral { background: var(--coral); }
    .dot-gold { background: var(--gold); }
    .dot-peri { background: var(--periwinkle); }

    .doc-meta-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 10px;
    }
    .file-badge {
        display: inline-block;
        background: var(--coral-badge);
        color: #141420;
        font-size: 0.7rem;
        font-weight: 800;
        padding: 3px 8px;
        border-radius: 5px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .doc-filename {
        font-size: 0.88rem;
        font-weight: 600;
        color: var(--text);
        margin-left: 8px;
    }
    .page-tag {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        color: var(--muted);
    }
    .doc-canvas {
        background: var(--surface-deep);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 16px;
        font-size: 0.88rem;
        line-height: 1.75;
        color: #D8D9EC;
        white-space: pre-wrap;
        min-height: 410px;
    }
    .doc-empty {
        background: var(--surface-deep);
        border: 2px dashed var(--border);
        border-radius: 10px;
        padding: 3rem 1.5rem;
        text-align: center;
        color: var(--muted);
        margin-top: 12px;
    }
    .hl-line {
        background: rgba(142, 141, 245, 0.25);
        border-bottom: 2px solid var(--periwinkle);
        color: #FFFFFF;
        padding: 1px 4px;
        border-radius: 4px;
        font-weight: 600;
    }

    .q-bubble {
        background: var(--bubble-user);
        color: var(--text);
        padding: 12px 16px;
        border-radius: 10px;
        font-size: 0.9rem;
        line-height: 1.5;
        margin-bottom: 10px;
        border: 1px solid rgba(255, 255, 255, 0.04);
    }
    .a-card {
        background: var(--surface-deep);
        color: var(--text);
        padding: 14px 16px;
        border-radius: 10px;
        border: 1px solid var(--border-accent);
        font-size: 0.9rem;
        line-height: 1.6;
        margin-bottom: 8px;
        white-space: pre-wrap;
    }

    .stButton > button[kind="primary"] {
        background: var(--coral-badge) !important;
        color: #141420 !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: var(--coral) !important;
    }
    .stButton > button[kind="secondary"] {
        background: rgba(142, 141, 245, 0.08) !important;
        color: #D4D3FF !important;
        border: 1px solid var(--periwinkle) !important;
        border-radius: 999px !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.74rem !important;
        font-weight: 500 !important;
        padding: 0.2rem 0.65rem !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background: rgba(232, 139, 132, 0.16) !important;
        border-color: var(--coral) !important;
        color: #FFFFFF !important;
    }

    .mono-footer {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        color: var(--muted);
        margin-top: 10px;
        text-align: right;
        letter-spacing: 0.3px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Helper: Render PDF page image with PyMuPDF highlights
# ---------------------------------------------------------------------------
def render_pdf_page_image(pdf_path: str, page_num: int, highlight_text: str = ""):
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    page_idx = max(0, min(page_num - 1, total_pages - 1))
    page = doc[page_idx]

    if highlight_text:
        for line in highlight_text.splitlines():
            clean = line.strip()
            if len(clean) > 12:
                for rect in page.search_for(clean[:70]):
                    annot = page.add_highlight_annot(rect)
                    annot.set_colors(stroke=(0.56, 0.55, 0.96))  # Periwinkle highlight
                    annot.update()

    pix = page.get_pixmap(dpi=150)
    img_bytes = pix.tobytes("png")
    doc.close()
    return img_bytes, total_pages


# ---------------------------------------------------------------------------
# Engine & Session State
# ---------------------------------------------------------------------------
@st.cache_resource
def get_engine():
    return RAGEngine(notes_dir=NOTES_DIR)


engine = get_engine()

for key, default in {
    "messages": [],
    "viewer_doc": None,
    "viewer_page": 1,
    "highlight_page": None,
    "highlight_text": None,
    "active_docs": {},
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

docs = engine.list_documents()
for d in docs:
    if d["name"] not in st.session_state.active_docs:
        st.session_state.active_docs[d["name"]] = True

# ---------------------------------------------------------------------------
# Sidebar — Knowledge Base
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 📂 Knowledge Base")
    uploaded = st.file_uploader(
        "Upload PDF, Markdown, or Text",
        type=["pdf", "md", "txt"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    if st.button("Process & Index", type="primary", use_container_width=True):
        if uploaded:
            saved_paths = []
            for u in uploaded:
                path = os.path.join(NOTES_DIR, u.name)
                with open(path, "wb") as f:
                    f.write(u.getbuffer())
                saved_paths.append(path)
                st.session_state.active_docs[u.name] = True
            with st.spinner("Chunking & embedding..."):
                engine.add_notes(saved_paths)
            st.session_state.viewer_doc = uploaded[-1].name
            st.session_state.viewer_page = 1
            st.session_state.highlight_page = None
            st.session_state.highlight_text = None
            st.success(f"Indexed {len(saved_paths)} file(s).")
            st.rerun()
        else:
            st.warning("Select at least one file.")

    st.caption(f"Active chunks in FAISS: **{engine.count_chunks()}**")
    st.divider()

    if docs:
        st.markdown("**Indexed Documents**")
        for d in docs:
            c1, c2, c3 = st.columns([0.15, 0.65, 0.2])
            with c1:
                checked = st.checkbox(
                    "use",
                    value=st.session_state.active_docs.get(d["name"], True),
                    key=f"chk_{d['name']}",
                    label_visibility="collapsed",
                )
                st.session_state.active_docs[d["name"]] = checked
            with c2:
                if st.button(
                    d["name"][:18],
                    key=f"open_{d['name']}",
                    use_container_width=True,
                ):
                    st.session_state.viewer_doc = d["name"]
                    st.session_state.viewer_page = 1
                    st.session_state.highlight_page = None
                    st.session_state.highlight_text = None
                    st.rerun()
            with c3:
                if st.button("✕", key=f"del_{d['name']}", help="Delete"):
                    if engine.delete_document(d["name"]):
                        st.session_state.active_docs.pop(d["name"], None)
                        if st.session_state.viewer_doc == d["name"]:
                            st.session_state.viewer_doc = None
                        st.rerun()
    else:
        st.info("Upload a PDF, .md, or .txt note to start.")

    if st.session_state.messages:
        st.divider()
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

# ---------------------------------------------------------------------------
# Blueprint Hero Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="bp-header">
        <div class="bp-pill">RAG Workspace</div>
        <h1 class="bp-title">Chat with PDFs <span>with citations</span></h1>
        <div class="bp-sub">Chunking, embeddings and vector search over your notes</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Main Split-Screen Window (Left: Document Preview | Right: Cited Chat)
# ---------------------------------------------------------------------------
left_col, right_col = st.columns([1.05, 1], gap="medium")

# --- LEFT PANEL: Visual PDF / Text Document Card ---
with left_col:
    with st.container(height=600, border=True):
        st.markdown(
            """
            <div class="mac-bar">
                <div class="mac-dots">
                    <span class="dot dot-coral"></span>
                    <span class="dot dot-gold"></span>
                    <span class="dot dot-peri"></span>
                </div>
                <span class="page-tag">document preview</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        doc_names = [d["name"] for d in docs]
        current_doc = st.session_state.viewer_doc
        if current_doc not in doc_names and doc_names:
            current_doc = doc_names[0]
            st.session_state.viewer_doc = current_doc

        if not docs or current_doc not in doc_names:
            st.markdown(
                """
                <div class="doc-empty">
                    Upload a PDF, .md, or .txt file in the sidebar.<br/>
                    Cited passages will highlight here automatically.
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            doc_path = engine.get_document_path(current_doc)
            ext = os.path.splitext(current_doc)[1].lower()
            ext_label = ext.replace(".", "").upper() or "DOC"

            if ext == ".pdf" and doc_path:
                active_hl = (
                    st.session_state.highlight_text
                    if st.session_state.highlight_page == st.session_state.viewer_page
                    else ""
                )
                img_bytes, total_pages = render_pdf_page_image(
                    doc_path, st.session_state.viewer_page, active_hl or ""
                )
                page_num = max(1, min(st.session_state.viewer_page, total_pages))

                st.markdown(
                    f"""
                    <div class="doc-meta-row">
                        <div>
                            <span class="file-badge">{ext_label}</span>
                            <span class="doc-filename">{html.escape(current_doc)}</span>
                        </div>
                        <span class="page-tag">p. {page_num} / {total_pages}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                nav1, nav2 = st.columns(2)
                with nav1:
                    if st.button("◀ Prev", disabled=(page_num <= 1), use_container_width=True):
                        st.session_state.viewer_page = max(1, page_num - 1)
                        st.session_state.highlight_page = None
                        st.session_state.highlight_text = None
                        st.rerun()
                with nav2:
                    if st.button("Next ▶", disabled=(page_num >= total_pages), use_container_width=True):
                        st.session_state.viewer_page = min(total_pages, page_num + 1)
                        st.session_state.highlight_page = None
                        st.session_state.highlight_text = None
                        st.rerun()

                st.image(img_bytes, use_container_width=True)
            else:
                pages = engine.get_document_pages(current_doc)
                page_text = pages[0][1] if pages else ""

                st.markdown(
                    f"""
                    <div class="doc-meta-row">
                        <div>
                            <span class="file-badge">{ext_label}</span>
                            <span class="doc-filename">{html.escape(current_doc)}</span>
                        </div>
                        <span class="page-tag">p. 1 / 1</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                escaped = html.escape(page_text)
                if st.session_state.highlight_text:
                    hl = html.escape(st.session_state.highlight_text.strip())
                    if hl and hl in escaped:
                        escaped = escaped.replace(
                            hl, f'<span class="hl-line">{hl}</span>', 1
                        )
                st.markdown(
                    f'<div class="doc-canvas">{escaped}</div>',
                    unsafe_allow_html=True,
                )

# --- RIGHT PANEL: Cited Q&A ---
with right_col:
    with st.container(height=600, border=True):
        st.markdown(
            """
            <div class="mac-bar">
                <span style="font-weight: 700; font-size: 0.92rem;">Cited Q&amp;A</span>
                <span class="page-tag">click [S#] to jump</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not st.session_state.messages:
            st.markdown(
                """
                <div class="doc-empty">
                    Ask a question about your uploaded notes. Every answer will appear here with clickable <code>[S1] p. X</code> citation pills underneath.
                </div>
                """,
                unsafe_allow_html=True,
            )

        for msg_idx, msg in enumerate(st.session_state.messages):
            safe_text = html.escape(msg["content"])
            if msg["role"] == "user":
                st.markdown(
                    f'<div class="q-bubble">{safe_text}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="a-card">{safe_text}</div>',
                    unsafe_allow_html=True,
                )
                sources = msg.get("sources", [])
                if sources:
                    cols = st.columns(len(sources))
                    for src_idx, src in enumerate(sources):
                        src_name = os.path.basename(
                            src["metadata"].get("source", "doc")
                        )
                        page = int(src["metadata"].get("page", 1))
                        score = src.get("score", 0.0)
                        pill_label = f"[S{src_idx + 1}] p. {page}"
                        with cols[src_idx]:
                            if st.button(
                                pill_label,
                                key=f"cite_{msg_idx}_{src_idx}",
                                help=f"{src_name} — Page {page} (similarity: {score})",
                                use_container_width=True,
                            ):
                                st.session_state.viewer_doc = src_name
                                st.session_state.viewer_page = page
                                st.session_state.highlight_page = page
                                st.session_state.highlight_text = src["content"][:180]
                                st.rerun()

# Subtle monospace footer matching the blueprint graphic
st.markdown(
    f'<div class="mono-footer">all-MiniLM-L6-v2 &nbsp;·&nbsp; faiss &nbsp;·&nbsp; cosine ≥ {engine.min_similarity} &nbsp;·&nbsp; {engine.count_chunks()} chunks</div>',
    unsafe_allow_html=True,
)

# Pinned Chat Input
user_input = st.chat_input("Ask a question about your notes...")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    selected_files = [
        name for name, checked in st.session_state.active_docs.items() if checked
    ]
    with st.spinner("Searching chunks..."):
        result = engine.ask(user_input, allowed_docs=selected_files)
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["answer"],
            "sources": result.get("sources", []),
        }
    )
    st.rerun()