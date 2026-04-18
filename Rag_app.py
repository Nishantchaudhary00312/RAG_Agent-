import streamlit as st
import re
import os

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="YouTube RAG Summarizer",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
}

/* Hide default Streamlit chrome */
#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 2rem; max-width: 780px;}

/* ── Hero ── */
.hero {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    border-radius: 20px;
    padding: 2.5rem 2rem 2rem;
    text-align: center;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(circle at 70% 30%, rgba(139,92,246,.25) 0%, transparent 60%);
}
.hero h1 {
    font-size: 2.2rem; font-weight: 700;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin: 0 0 .5rem;
}
.hero p { color: #94a3b8; font-size: 1rem; margin: 0; }
.hero .badge {
    display: inline-block; margin-top: .8rem;
    background: rgba(139,92,246,.2); border: 1px solid rgba(139,92,246,.4);
    color: #a78bfa; border-radius: 999px; padding: .25rem .8rem;
    font-size: .75rem; font-family: 'JetBrains Mono', monospace;
}

/* ── Cards ── */
.card {
    background: #1e1b2e; border: 1px solid #2d2b45;
    border-radius: 14px; padding: 1.4rem 1.6rem; margin-bottom: 1.2rem;
}
.card-title {
    font-size: .7rem; font-weight: 600; letter-spacing: .12em;
    color: #7c6fcd; text-transform: uppercase; margin-bottom: .8rem;
}

/* ── Input ── */
.stTextInput > div > div > input {
    background: #13111f !important; border: 1px solid #3b3560 !important;
    border-radius: 10px !important; color: #e2e8f0 !important;
    font-family: 'JetBrains Mono', monospace !important;
    padding: .65rem 1rem !important; font-size: .9rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #7c3aed !important; box-shadow: 0 0 0 3px rgba(124,58,237,.2) !important;
}
.stTextInput label { color: #94a3b8 !important; font-size: .85rem !important; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #4f46e5) !important;
    color: #fff !important; border: none !important;
    border-radius: 10px !important; padding: .65rem 2rem !important;
    font-weight: 600 !important; font-size: .95rem !important;
    transition: all .2s !important; width: 100% !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 25px rgba(124,58,237,.4) !important;
}

/* ── Thumbnail frame ── */
.thumb-wrap {
    border-radius: 12px; overflow: hidden;
    border: 2px solid #3b3560; margin-bottom: 1rem;
}
.thumb-wrap img { width: 100%; display: block; }

/* ── Summary box ── */
.summary-box {
    background: #13111f; border: 1px solid #3b3560;
    border-left: 4px solid #7c3aed; border-radius: 10px;
    padding: 1.2rem 1.4rem; color: #cbd5e1;
    font-size: .95rem; line-height: 1.75;
    font-family: 'Space Grotesk', sans-serif;
}

/* ── Pill badges ── */
.pill {
    display: inline-block; background: rgba(124,58,237,.15);
    border: 1px solid rgba(124,58,237,.35); color: #a78bfa;
    border-radius: 999px; padding: .18rem .7rem;
    font-size: .73rem; margin: .1rem; font-family: 'JetBrains Mono', monospace;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: #7c3aed !important; }

/* ── Selectbox / radio ── */
.stSelectbox > div > div, .stRadio > div {
    background: #13111f !important; border-radius: 10px !important;
    border: 1px solid #3b3560 !important;
}

/* ── Chunk cards ── */
.chunk-card {
    background: #1a1730; border: 1px solid #2d2b45;
    border-radius: 8px; padding: .8rem 1rem;
    margin: .4rem 0; font-size: .82rem; color: #94a3b8;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Alert ── */
.err-box {
    background: rgba(239,68,68,.1); border: 1px solid rgba(239,68,68,.35);
    border-radius: 10px; padding: .9rem 1.2rem; color: #fca5a5;
    font-size: .9rem; margin-top: .8rem;
}
.ok-box {
    background: rgba(52,211,153,.1); border: 1px solid rgba(52,211,153,.35);
    border-radius: 10px; padding: .9rem 1.2rem; color: #6ee7b7;
    font-size: .9rem; margin-top: .8rem;
}

/* divider */
hr.glow { border: none; height: 1px;
    background: linear-gradient(90deg, transparent, #7c3aed55, transparent);
    margin: 1.5rem 0; }
</style>
""", unsafe_allow_html=True)


# ─── Hero Section ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🎬 YouTube RAG Summarizer</h1>
    <p>Paste any YouTube URL · Extract transcript · Get AI-powered insights</p>
    <span class="badge">HuggingFace · FAISS · LangChain · GPT-2</span>
</div>
""", unsafe_allow_html=True)


# ─── Helpers ────────────────────────────────────────────────────────────────────
def extract_video_id(url: str):
    patterns = [
        r"(?:v=)([a-zA-Z0-9_-]{11})",
        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        r"(?:embed/)([a-zA-Z0-9_-]{11})",
        r"(?:shorts/)([a-zA-Z0-9_-]{11})",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return None


@st.cache_resource(show_spinner=False)
def load_models():
    """Load embeddings + LLM once and cache."""
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_community.llms import HuggingFacePipeline
    from transformers import pipeline

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    pipe = pipeline(
        "text-generation",
        model="gpt2",
        max_new_tokens=300,
        truncation=True,
    )
    llm = HuggingFacePipeline(pipeline=pipe)
    return embeddings, llm


def get_transcript(video_id: str):
    from youtube_transcript_api import YouTubeTranscriptApi
    ytt = YouTubeTranscriptApi()
    try:
        tlist = ytt.fetch(video_id, languages=["en"])
    except Exception:
        tlist = ytt.fetch(video_id)
    return " ".join(chunk.text for chunk in tlist)


def build_rag_chain(transcript: str, embeddings, llm):
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.vectorstores import FAISS
    from langchain_core.prompts import PromptTemplate
    from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
    from langchain_core.output_parsers import StrOutputParser

    # 1. Split
    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=200)
    chunks = splitter.create_documents([transcript])

    # 2. Embed + store
    vector_store = FAISS.from_documents(chunks, embeddings)

    # 3. Retriever
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 4})

    # 4. Prompt
    prompt = PromptTemplate(
        template="""You are a helpful assistant.
Answer ONLY from the provided transcript context.
If the context is insufficient, say "I don't have enough context to answer that."

Context:
{context}

Question: {question}

Answer:""",
        input_variables=["context", "question"],
    )

    MAX_CTX = 800

    def format_docs(docs):
        return "\n\n".join(d.page_content for d in docs)[:MAX_CTX]

    chain = (
        RunnableParallel({
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough(),
        })
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain, len(chunks), vector_store


def clean_answer(raw: str, question: str) -> str:
    """Strip the echoed prompt; keep only the answer part."""
    # GPT-2 echoes the full prompt — extract text after "Answer:"
    marker = "Answer:"
    if marker in raw:
        answer = raw.split(marker)[-1].strip()
        # Cut off if it starts repeating the prompt
        for stop in ["You are a helpful", "Context:", "Question:"]:
            if stop in answer:
                answer = answer[:answer.index(stop)].strip()
        return answer if answer else raw
    return raw.strip()


# ─── Session State ──────────────────────────────────────────────────────────────
if "chain" not in st.session_state:
    st.session_state.chain = None
if "video_id" not in st.session_state:
    st.session_state.video_id = None
if "transcript" not in st.session_state:
    st.session_state.transcript = None
if "n_chunks" not in st.session_state:
    st.session_state.n_chunks = 0
if "history" not in st.session_state:
    st.session_state.history = []


# ─── URL Input Card ──────────────────────────────────────────────────────────────
st.markdown('<div class="card"><div class="card-title">① Enter YouTube URL</div>', unsafe_allow_html=True)
url_input = st.text_input("", placeholder="https://www.youtube.com/watch?v=bp34b7foQoM", label_visibility="collapsed")
load_btn = st.button("🔍  Load Video & Build Index")
st.markdown('</div>', unsafe_allow_html=True)

if load_btn:
    if not url_input.strip():
        st.markdown('<div class="err-box">⚠️ Please enter a YouTube URL first.</div>', unsafe_allow_html=True)
    else:
        vid = extract_video_id(url_input.strip())
        if not vid:
            st.markdown('<div class="err-box">❌ Could not extract a valid video ID. Check the URL.</div>', unsafe_allow_html=True)
        else:
            # Load models
            with st.spinner("Loading AI models (first run may take ~30 s)…"):
                try:
                    embeddings, llm = load_models()
                except Exception as e:
                    st.markdown(f'<div class="err-box">❌ Model loading failed: {e}</div>', unsafe_allow_html=True)
                    st.stop()

            # Fetch transcript
            with st.spinner("Fetching YouTube transcript…"):
                try:
                    transcript = get_transcript(vid)
                except Exception as e:
                    st.markdown(f'<div class="err-box">❌ Transcript error: {e}<br><small>Video may not have captions or may be region-restricted.</small></div>', unsafe_allow_html=True)
                    st.stop()

            # Build chain
            with st.spinner("Splitting text, generating embeddings, building FAISS index…"):
                try:
                    chain, n_chunks, _ = build_rag_chain(transcript, embeddings, llm)
                except Exception as e:
                    st.markdown(f'<div class="err-box">❌ RAG pipeline error: {e}</div>', unsafe_allow_html=True)
                    st.stop()

            st.session_state.chain = chain
            st.session_state.video_id = vid
            st.session_state.transcript = transcript
            st.session_state.n_chunks = n_chunks
            st.session_state.history = []
            st.rerun()


# ─── Video Info Panel ────────────────────────────────────────────────────────────
if st.session_state.video_id:
    vid = st.session_state.video_id

    st.markdown('<hr class="glow">', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.6])
    with col1:
        st.markdown(
            f'<div class="thumb-wrap"><img src="https://img.youtube.com/vi/{vid}/hqdefault.jpg"></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(f"""
<div class="card" style="height:100%; box-sizing:border-box;">
  <div class="card-title">Video Loaded ✓</div>
  <div>
    <span class="pill">video_id: {vid}</span>
    <span class="pill">{st.session_state.n_chunks} chunks</span>
    <span class="pill">FAISS index ready</span>
  </div>
  <div style="margin-top:.8rem; color:#94a3b8; font-size:.83rem;">
    Transcript: {len(st.session_state.transcript):,} characters<br>
    Embeddings: sentence-transformers/all-MiniLM-L6-v2<br>
    LLM: GPT-2 (local, free)
  </div>
  <div style="margin-top:.8rem;">
    <a href="https://youtube.com/watch?v={vid}" target="_blank"
       style="color:#7c6fcd; font-size:.83rem; text-decoration:none;">
      ▶ Open on YouTube ↗
    </a>
  </div>
</div>
""", unsafe_allow_html=True)

    # ── Quick-action buttons ──────────────────────────────────────────────────
    st.markdown('<div class="card"><div class="card-title">② Quick Questions</div>', unsafe_allow_html=True)
    quick_cols = st.columns(3)
    quick_qs = [
        "Summarize this video",
        "What are the key points?",
        "What is the main message?",
    ]
    for i, q in enumerate(quick_qs):
        if quick_cols[i].button(q, key=f"quick_{i}"):
            st.session_state.history.append({"q": q, "a": None})
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Custom Question ────────────────────────────────────────────────────────
    st.markdown('<div class="card"><div class="card-title">③ Ask Your Own Question</div>', unsafe_allow_html=True)
    custom_q = st.text_input("", placeholder="e.g. What did the speaker say about failure?", key="custom_q", label_visibility="collapsed")
    ask_btn = st.button("💬  Ask")
    st.markdown('</div>', unsafe_allow_html=True)

    if ask_btn and custom_q.strip():
        st.session_state.history.append({"q": custom_q.strip(), "a": None})
        st.rerun()

    # ── Process any unanswered question ────────────────────────────────────────
    pending = next((i for i, h in enumerate(st.session_state.history) if h["a"] is None), None)
    if pending is not None:
        q = st.session_state.history[pending]["q"]
        with st.spinner(f"Thinking about: \"{q}\"…"):
            try:
                raw = st.session_state.chain.invoke(q)
                answer = clean_answer(raw, q)
                if len(answer) < 10:
                    answer = "(GPT-2 did not generate a meaningful answer. Try a simpler question or upgrade to a better LLM.)"
            except Exception as e:
                answer = f"Error during generation: {e}"
        st.session_state.history[pending]["a"] = answer
        st.rerun()

    # ── History ────────────────────────────────────────────────────────────────
    if st.session_state.history:
        st.markdown('<hr class="glow">', unsafe_allow_html=True)
        st.markdown('<div class="card-title" style="padding-left:.2rem">📝 Q&A History</div>', unsafe_allow_html=True)
        for item in reversed(st.session_state.history):
            if item["a"] is None:
                continue
            st.markdown(f"""
<div style="margin-bottom:1.2rem;">
  <div style="color:#a78bfa; font-size:.85rem; font-weight:600; margin-bottom:.4rem;">
    🙋 {item['q']}
  </div>
  <div class="summary-box">{item['a']}</div>
</div>
""", unsafe_allow_html=True)

        if st.button("🗑  Clear History", key="clear"):
            st.session_state.history = []
            st.rerun()

    # ── Transcript Preview ────────────────────────────────────────────────────
    with st.expander("📄 View Raw Transcript"):
        st.markdown(f'<div class="chunk-card">{st.session_state.transcript[:3000]}…</div>', unsafe_allow_html=True)

else:
    # ── Instructions when no video loaded ──────────────────────────────────────
    st.markdown("""
<div class="card" style="text-align:center; padding: 2rem;">
  <div style="font-size:3rem; margin-bottom:1rem;">🎬</div>
  <div style="color:#7c6fcd; font-weight:600; font-size:1.05rem; margin-bottom:.5rem;">
    How it works
  </div>
  <div style="color:#64748b; font-size:.9rem; line-height:1.8;">
    1. Paste a YouTube URL above<br>
    2. Click <strong style="color:#a78bfa">Load Video</strong> — transcript is fetched & indexed<br>
    3. Ask any question about the video content<br>
    4. Get answers powered by RAG (Retrieval-Augmented Generation)
  </div>
  <div style="margin-top:1.2rem;">
    <span class="pill">Free & Local</span>
    <span class="pill">No OpenAI Key Needed</span>
    <span class="pill">FAISS Vector DB</span>
  </div>
</div>

<div class="card">
  <div class="card-title">Tech Stack (matches your Rag_.ipynb)</div>
  <div style="display:grid; grid-template-columns:1fr 1fr; gap:.5rem;">
    <div class="chunk-card">📦 youtube-transcript-api</div>
    <div class="chunk-card">🔪 RecursiveCharacterTextSplitter</div>
    <div class="chunk-card">🧠 HuggingFaceEmbeddings (all-MiniLM-L6-v2)</div>
    <div class="chunk-card">🗄 FAISS Vector Store</div>
    <div class="chunk-card">🤖 GPT-2 via HuggingFacePipeline</div>
    <div class="chunk-card">⛓ LangChain LCEL Chain</div>
  </div>
</div>
""", unsafe_allow_html=True)