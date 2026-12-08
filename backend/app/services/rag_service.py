from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document as LCDocument
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings
from app.services.llm_factory import get_embeddings

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=120,
    separators=["\n\n", "\n", ". ", " ", ""],
)


def _index_path(session_id: str) -> Path:
    return Path(settings.faiss_dir) / session_id


def index_session_documents(session_id: str, resume_text: str, jd_text: str) -> int:
    """Chunk resume and JD text, embed with Gemini, and persist a FAISS index for the session."""
    docs: list[LCDocument] = []
    for chunk in _splitter.split_text(resume_text):
        docs.append(LCDocument(page_content=chunk, metadata={"source": "resume"}))
    for chunk in _splitter.split_text(jd_text):
        docs.append(LCDocument(page_content=chunk, metadata={"source": "jd"}))

    if not docs:
        raise ValueError("No text content available to index.")

    embeddings = get_embeddings()
    vectorstore = FAISS.from_documents(docs, embeddings)

    target_dir = _index_path(session_id)
    target_dir.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(target_dir))
    return len(docs)


def retrieve_context(session_id: str, query: str, k: int = 5) -> str:
    """Retrieve top-k relevant resume/JD chunks from the session's FAISS index."""
    target_dir = _index_path(session_id)
    if not target_dir.exists():
        return ""

    embeddings = get_embeddings()
    vectorstore = FAISS.load_local(
        str(target_dir),
        embeddings,
        allow_dangerous_deserialization=True,
    )
    results = vectorstore.similarity_search(query, k=k)
    formatted = []
    for doc in results:
        source = doc.metadata.get("source", "document").upper()
        formatted.append(f"[{source}]\n{doc.page_content}")
    return "\n\n---\n\n".join(formatted)
