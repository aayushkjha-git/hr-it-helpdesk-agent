import sys

try:
    import pysqlite3.dbapi2 as pysqlite3_mod
    if hasattr(pysqlite3_mod, "sqlite_version_info"):
        sys.modules["sqlite3"] = pysqlite3_mod
except ImportError:
    pass
from pathlib import Path
import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings
from fastembed import TextEmbedding

# 1. Define where our policy docs live and where ChromaDB will save its index
POLICIES_DIR = Path(__file__).resolve().parent.parent / "data" / "policies"
CHROMA_DIR = Path(__file__).resolve().parent.parent / "chroma_db"
COLLECTION_NAME = "hr_it_policies"


# 2. Custom local embedding engine (fixes the Python 3.13 tokenizer error)
class LocalFastEmbedFunction(EmbeddingFunction):
    def __init__(self):
        self.model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

    def __call__(self, input: Documents) -> Embeddings:
        return [embedding.tolist() for embedding in self.model.embed(input)]


def get_chroma_collection():
    """Open (or create) our local ChromaDB vector database collection."""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=LocalFastEmbedFunction(),
    )


def ingest_policies():
    """Read all .md policy files, split them by section, and store them in ChromaDB."""
    collection = get_chroma_collection()

    documents = []
    metadatas = []
    ids = []

    if not POLICIES_DIR.exists():
        raise FileNotFoundError(f"Policies folder not found at {POLICIES_DIR}")

    for file_path in sorted(POLICIES_DIR.glob("*.md")):
        content = file_path.read_text(encoding="utf-8")
        sections = content.split("\n## ")

        for idx, raw_section in enumerate(sections):
            clean_text = raw_section.strip()
            if not clean_text:
                continue

            lines = clean_text.splitlines()
            section_title = lines[0].lstrip("#").strip()
            chunk_text = clean_text if idx == 0 else f"## {clean_text}"

            documents.append(chunk_text)
            metadatas.append({
                "source": file_path.name,
                "section": section_title,
            })
            ids.append(f"{file_path.stem}_sec_{idx}")

    if documents:
        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )
        print(f"Indexed {len(documents)} policy sections into ChromaDB at '{CHROMA_DIR}'.")


def search_policies(query: str, top_k: int = 3) -> str:
    """Search HR and IT policy documents and return matching sections with source citations."""
    collection = get_chroma_collection()

    if collection.count() == 0:
        ingest_policies()

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
    )

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    if not docs:
        return "No relevant HR or IT policy documents found."

    formatted_chunks = []
    for doc, meta, dist in zip(docs, metas, distances):
        # Filter out unrelated noise
        if dist > 1.1:
            continue
        source_tag = f"[Source: {meta['source']} | Section: {meta['section']}]"
        formatted_chunks.append(f"{source_tag}\n{doc}")

    if not formatted_chunks:
        return "No relevant HR or IT policy found for that question."

    return "\n\n---\n\n".join(formatted_chunks)


if __name__ == "__main__":
    ingest_policies()
    print("\n--- Testing Search: 'How many days can I WFH and what is internet allowance?' ---\n")
    print(search_policies("How many days can I WFH and what is internet allowance?"))