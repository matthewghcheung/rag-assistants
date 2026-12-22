"""Streamlit app: three RAG assistants on one shared engine. Run: streamlit run app.py"""
import os

import streamlit as st

from rag.assistants import ASSISTANTS
from rag.engine import RagIndex, answer

st.set_page_config(page_title="RAG Insight Assistants", page_icon="🔎", layout="wide")


def get_api_key():
    try:
        return st.secrets.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    except Exception:
        return os.environ.get("ANTHROPIC_API_KEY")


@st.cache_resource(show_spinner="Indexing documents...")
def load_index(folder, uploads):
    return RagIndex.from_folder(folder, list(uploads))


with st.sidebar:
    st.title("RAG Insight Assistants")
    name = st.radio("Choose an assistant", list(ASSISTANTS))
    cfg = ASSISTANTS[name]
    st.caption(cfg["intro"])
    files = st.file_uploader("Add your own documents (PDF, TXT, MD)",
                             type=["pdf", "txt", "md"], accept_multiple_files=True)
    k = st.slider("Passages to retrieve", 3, 8, 5)
    st.divider()
    st.caption("Built by Matthew Cheung. Answers come only from the documents, with citations.")

st.header(name)
uploads = tuple((f.name, f.getvalue()) for f in files or [])
try:
    index = load_index(cfg["folder"], uploads)
except ValueError:
    st.info("No documents yet. Upload PDFs in the sidebar to start.")
    st.stop()

st.caption(f"{len({c.source for c in index.chunks})} documents, {len(index.chunks)} passages indexed")
example = st.selectbox("Try an example", ["(type your own)"] + cfg["examples"])
question = st.text_input("Your question", value="" if example == "(type your own)" else example)

if question:
    hits = index.search(question, k=k)
    with st.spinner("Thinking..."):
        reply = answer(question, hits, cfg["system"], api_key=get_api_key())
    if reply is None:
        st.warning("No Anthropic API key set, so showing the retrieved passages only.")
    else:
        st.markdown(reply)
    with st.expander("Sources used", expanded=reply is None):
        for i, (chunk, score) in enumerate(hits, 1):
            st.markdown(f"**[{i}] {chunk.source}**  ·  relevance {score:.2f}")
            st.text(chunk.text[:1200])
