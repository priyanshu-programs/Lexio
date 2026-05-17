import streamlit as st
import time
import random

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Lexio — AI Document Chatbot",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS — Premium Dark UI
# ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Fira+Code:wght@400;500&display=swap');

    /* ── Global ── */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* ── Hide default Streamlit branding ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ── Sidebar styling ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D0D1A 0%, #12122A 100%);
        border-right: 1px solid rgba(123, 97, 255, 0.15);
    }

    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #FFFFFF;
    }

    /* ── Chat message styling ── */
    .stChatMessage {
        border-radius: 16px;
        border: 1px solid rgba(123, 97, 255, 0.08);
        background: rgba(26, 26, 46, 0.5);
        backdrop-filter: blur(10px);
        margin-bottom: 8px;
    }

    /* ── Chat input ── */
    .stChatInput {
        border-radius: 16px;
    }

    .stChatInput > div {
        border-radius: 16px;
        border: 1px solid rgba(123, 97, 255, 0.25);
        background: rgba(26, 26, 46, 0.8);
    }

    .stChatInput > div:focus-within {
        border-color: #7B61FF;
        box-shadow: 0 0 20px rgba(123, 97, 255, 0.15);
    }

    /* ── File uploader ── */
    section[data-testid="stFileUploader"] {
        border-radius: 16px;
    }

    section[data-testid="stFileUploader"] > div {
        border-radius: 16px;
        border: 2px dashed rgba(123, 97, 255, 0.3);
        background: rgba(123, 97, 255, 0.05);
    }

    section[data-testid="stFileUploader"] > div:hover {
        border-color: #7B61FF;
        background: rgba(123, 97, 255, 0.1);
    }

    /* ── Buttons ── */
    .stButton > button {
        border-radius: 12px;
        border: 1px solid rgba(123, 97, 255, 0.3);
        background: linear-gradient(135deg, #7B61FF 0%, #6246EA 100%);
        color: white;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        padding: 8px 24px;
        transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    }

    .stButton > button:hover {
        transform: translateY(-1px) scale(1.02);
        box-shadow: 0 8px 25px rgba(123, 97, 255, 0.35);
        border-color: #7B61FF;
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        border-radius: 12px;
        background: rgba(26, 26, 46, 0.5);
        border: 1px solid rgba(123, 97, 255, 0.1);
    }

    /* ── Metrics / Status cards ── */
    div[data-testid="stMetric"] {
        background: rgba(26, 26, 46, 0.6);
        border: 1px solid rgba(123, 97, 255, 0.1);
        border-radius: 16px;
        padding: 16px;
    }

    /* ── Custom scrollbar ── */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-track {
        background: #0A0A14;
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(123, 97, 255, 0.3);
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(123, 97, 255, 0.5);
    }

    /* ── Hero section ── */
    .hero-title {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #FFFFFF 0%, #7B61FF 50%, #B794F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.15;
        margin-bottom: 0;
        letter-spacing: -0.03em;
    }

    .hero-subtitle {
        font-size: 1.05rem;
        color: rgba(224, 224, 224, 0.6);
        font-weight: 300;
        line-height: 1.6;
        max-width: 540px;
        margin-top: 12px;
    }

    .brand-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 16px;
        border-radius: 100px;
        background: rgba(123, 97, 255, 0.1);
        border: 1px solid rgba(123, 97, 255, 0.2);
        color: #7B61FF;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 20px;
        font-family: 'Fira Code', monospace;
    }

    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #22C55E;
        display: inline-block;
        animation: pulse-dot 2s ease-in-out infinite;
    }

    @keyframes pulse-dot {
        0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.4); }
        50% { opacity: 0.8; box-shadow: 0 0 0 6px rgba(34, 197, 94, 0); }
    }

    .feature-card {
        background: rgba(26, 26, 46, 0.5);
        border: 1px solid rgba(123, 97, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        transition: all 0.3s ease;
    }

    .feature-card:hover {
        border-color: rgba(123, 97, 255, 0.3);
        transform: translateY(-2px);
    }

    .feature-icon {
        font-size: 1.6rem;
        margin-bottom: 12px;
    }

    .feature-title {
        font-size: 1rem;
        font-weight: 600;
        color: #FFFFFF;
        margin-bottom: 6px;
    }

    .feature-desc {
        font-size: 0.85rem;
        color: rgba(224, 224, 224, 0.5);
        line-height: 1.5;
    }

    .sidebar-section {
        background: rgba(123, 97, 255, 0.05);
        border: 1px solid rgba(123, 97, 255, 0.1);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
    }

    .sidebar-label {
        font-family: 'Fira Code', monospace;
        font-size: 0.7rem;
        color: rgba(123, 97, 255, 0.7);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 8px;
    }

    .tech-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 100px;
        background: rgba(123, 97, 255, 0.1);
        border: 1px solid rgba(123, 97, 255, 0.15);
        color: rgba(224, 224, 224, 0.7);
        font-size: 0.72rem;
        font-family: 'Fira Code', monospace;
        margin: 3px 4px 3px 0;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "documents_loaded" not in st.session_state:
    st.session_state.documents_loaded = False
if "uploaded_file_names" not in st.session_state:
    st.session_state.uploaded_file_names = []


# ─────────────────────────────────────────────
# DEMO RESPONSES (simulated RAG)
# ─────────────────────────────────────────────
DEMO_RESPONSES = [
    "Based on the uploaded document, the key findings indicate that the framework utilizes a multi-layered approach to data processing. Specifically, **Section 3.2** outlines the retrieval-augmented generation pipeline that combines semantic search with contextual compression.\n\n> *Source: Document.pdf — Page 12*",
    "The document describes three primary methodologies:\n\n1. **Vector Embedding** — Converting text chunks into high-dimensional representations\n2. **Similarity Search** — FAISS-powered nearest neighbor retrieval\n3. **Contextual Synthesis** — LLM-based answer generation grounded in retrieved passages\n\n> *Source: Document.pdf — Pages 4-7*",
    "According to the uploaded materials, the architecture follows a modular design pattern:\n\n- **Document Ingestion Layer** handles PDF parsing and text extraction\n- **Embedding Pipeline** processes chunks through the selected model\n- **Retrieval Engine** uses FAISS for sub-millisecond similarity search\n- **Generation Module** synthesizes coherent answers from retrieved context\n\n> *Source: Document.pdf — Page 23*",
    "The analysis from the document suggests that the system achieves **94.3% accuracy** on context-relevant queries while maintaining a latency under 200ms for retrieval operations. The hybrid search approach combining dense and sparse vectors contributes significantly to this performance.\n\n> *Source: Document.pdf — Pages 15-16*",
    "I found relevant information across multiple sections. The document emphasizes the importance of **chunk overlap** (recommended: 200 tokens) to preserve semantic coherence at chunk boundaries. This is critical for maintaining context integrity during retrieval.\n\n> *Source: Document.pdf — Page 8*",
]


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    # Brand
    st.markdown("""
    <div style="padding: 8px 0 24px 0;">
        <div style="font-size: 1.8rem; font-weight: 700; letter-spacing: -0.03em;">
            ⚡ <span style="background: linear-gradient(135deg, #FFFFFF, #7B61FF); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">Lexio</span>
        </div>
        <div style="font-size: 0.78rem; color: rgba(224,224,224,0.4); font-family: 'Fira Code', monospace; margin-top: 4px;">
            RAG Document Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Document Manager
    st.markdown("""
    <div class="sidebar-label">📁 DOCUMENT MANAGER</div>
    """, unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "Upload PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded_files:
        st.session_state.documents_loaded = True
        st.session_state.uploaded_file_names = [f.name for f in uploaded_files]

        for fname in st.session_state.uploaded_file_names:
            st.markdown(f"""
            <div style="display: flex; align-items: center; gap: 8px; padding: 8px 12px;
                        background: rgba(123, 97, 255, 0.08); border-radius: 10px;
                        margin-bottom: 6px; font-size: 0.82rem;">
                <span>📄</span>
                <span style="color: #E0E0E0; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                    {fname}
                </span>
                <span style="color: #22C55E; font-size: 0.7rem; font-family: 'Fira Code', monospace;">✓ indexed</span>
            </div>
            """, unsafe_allow_html=True)

        total_chunks = len(uploaded_files) * random.randint(42, 128)
        st.markdown(f"""
        <div style="margin-top: 12px; padding: 12px 16px; background: rgba(34, 197, 94, 0.08);
                    border: 1px solid rgba(34, 197, 94, 0.15); border-radius: 12px;">
            <div style="font-family: 'Fira Code', monospace; font-size: 0.72rem; color: rgba(34, 197, 94, 0.8); margin-bottom: 4px;">
                VECTOR STORE STATUS
            </div>
            <div style="font-size: 0.85rem; color: #22C55E; font-weight: 600;">
                🟢 {len(uploaded_files)} document{'s' if len(uploaded_files) > 1 else ''} · {total_chunks} chunks embedded
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="padding: 12px 16px; background: rgba(255, 200, 50, 0.06);
                    border: 1px solid rgba(255, 200, 50, 0.12); border-radius: 12px;">
            <div style="font-family: 'Fira Code', monospace; font-size: 0.72rem; color: rgba(255, 200, 50, 0.6); margin-bottom: 4px;">
                AWAITING DOCUMENTS
            </div>
            <div style="font-size: 0.82rem; color: rgba(255, 200, 50, 0.8);">
                🟡 Upload PDFs to begin
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Model Info
    st.markdown("""
    <div class="sidebar-label">🧠 MODEL CONFIGURATION</div>
    """, unsafe_allow_html=True)

    model_choice = st.selectbox(
        "LLM Model",
        ["meta-llama/llama-3-70b-instruct", "google/gemini-pro", "anthropic/claude-3-haiku", "openai/gpt-4o-mini"],
        label_visibility="collapsed",
    )

    st.markdown(f"""
    <div style="margin-top: 8px;">
        <div style="font-size: 0.75rem; color: rgba(224,224,224,0.35); margin-bottom: 6px;">Active Model</div>
        <div style="font-family: 'Fira Code', monospace; font-size: 0.78rem; color: #7B61FF;
                    padding: 8px 12px; background: rgba(123, 97, 255, 0.08); border-radius: 10px;">
            {model_choice.split('/')[-1]}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Tech Stack
    st.markdown("""
    <div class="sidebar-label">⚙️ TECH STACK</div>
    <div style="margin-top: 8px;">
        <span class="tech-pill">LangChain</span>
        <span class="tech-pill">FAISS</span>
        <span class="tech-pill">OpenRouter</span>
        <span class="tech-pill">Streamlit</span>
        <span class="tech-pill">PyPDF</span>
        <span class="tech-pill">Python 3.10+</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # New Chat + Clear buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 New Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
    with col2:
        if st.button("🗑️ Clear All", use_container_width=True):
            st.session_state.chat_history = []
            st.session_state.documents_loaded = False
            st.session_state.uploaded_file_names = []
            st.rerun()

    # Footer
    st.markdown("""
    <div style="position: fixed; bottom: 16px; left: 16px; right: auto;
                font-family: 'Fira Code', monospace; font-size: 0.68rem;
                color: rgba(224, 224, 224, 0.25);">
        <span class="status-dot"></span>&nbsp; System Operational · v1.0
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────

# Show hero section when no chat history
if not st.session_state.chat_history:
    st.markdown("&nbsp;", unsafe_allow_html=True)

    st.markdown("""
    <div class="brand-badge">
        <span class="status-dot"></span>
        RETRIEVAL-AUGMENTED GENERATION
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hero-title">
        Your documents,<br>answered instantly.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hero-subtitle">
        Upload any PDF. Ask any question. Lexio reads, retrieves, and reasons
        over your documents using a RAG pipeline — delivering precise, source-cited
        answers in seconds.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Feature cards
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🔍</div>
            <div class="feature-title">Semantic Retrieval</div>
            <div class="feature-desc">
                FAISS vector search finds the most relevant passages
                across all your uploaded documents in milliseconds.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📎</div>
            <div class="feature-title">Source Citations</div>
            <div class="feature-desc">
                Every answer comes with exact page references and
                source passages so you can verify the information.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🔒</div>
            <div class="feature-title">Privacy-First</div>
            <div class="feature-desc">
                Your documents are processed in-session. Nothing is stored
                permanently — your data stays yours.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # How it works
    st.markdown("""
    <div style="margin-top: 20px; padding: 28px 32px; background: rgba(26, 26, 46, 0.4);
                border: 1px solid rgba(123, 97, 255, 0.08); border-radius: 20px;">
        <div style="font-family: 'Fira Code', monospace; font-size: 0.72rem; color: rgba(123, 97, 255, 0.6);
                    text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 16px;">
            HOW IT WORKS
        </div>
        <div style="display: flex; gap: 32px; flex-wrap: wrap;">
            <div style="flex: 1; min-width: 180px;">
                <div style="font-family: 'Fira Code', monospace; font-size: 1.4rem; color: rgba(123, 97, 255, 0.3); margin-bottom: 6px;">01</div>
                <div style="font-size: 0.95rem; font-weight: 600; color: #FFFFFF; margin-bottom: 4px;">Upload</div>
                <div style="font-size: 0.8rem; color: rgba(224,224,224,0.4);">Drop your PDF documents into the sidebar</div>
            </div>
            <div style="flex: 1; min-width: 180px;">
                <div style="font-family: 'Fira Code', monospace; font-size: 1.4rem; color: rgba(123, 97, 255, 0.3); margin-bottom: 6px;">02</div>
                <div style="font-size: 0.95rem; font-weight: 600; color: #FFFFFF; margin-bottom: 4px;">Index</div>
                <div style="font-size: 0.8rem; color: rgba(224,224,224,0.4);">Lexio chunks, embeds, and indexes your content</div>
            </div>
            <div style="flex: 1; min-width: 180px;">
                <div style="font-family: 'Fira Code', monospace; font-size: 1.4rem; color: rgba(123, 97, 255, 0.3); margin-bottom: 6px;">03</div>
                <div style="font-size: 0.95rem; font-weight: 600; color: #FFFFFF; margin-bottom: 4px;">Ask</div>
                <div style="font-size: 0.8rem; color: rgba(224,224,224,0.4);">Ask anything — get answers with source citations</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# CHAT HISTORY DISPLAY
# ─────────────────────────────────────────────
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"], avatar="🧑‍💻" if msg["role"] == "user" else "⚡"):
        st.markdown(msg["content"])


# ─────────────────────────────────────────────
# CHAT INPUT
# ─────────────────────────────────────────────
if prompt := st.chat_input("Ask Lexio anything about your documents..."):
    # Add user message
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant", avatar="⚡"):
        if not st.session_state.documents_loaded:
            response = "Please upload a PDF document first using the sidebar. I need documents to search through before I can answer your questions."
            st.markdown(response)
        else:
            # Simulate thinking with streaming effect
            response = random.choice(DEMO_RESPONSES)
            placeholder = st.empty()
            streamed = ""
            for char in response:
                streamed += char
                placeholder.markdown(streamed + "▌")
                time.sleep(0.008)
            placeholder.markdown(response)

    st.session_state.chat_history.append({"role": "assistant", "content": response})
