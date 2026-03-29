from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

documents = []
index = None
rag_active = False


def create_embeddings(text):
    return model.encode(text)

def chunk_text(text, chunk_size=300):
    sentences = text.split(". ")
    chunks = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) < chunk_size:
            current += sentence + ". "
        else:
            chunks.append(current.strip())
            current = sentence + ". "

    if current:
        chunks.append(current.strip())

    return chunks


def store_document(text):
    global documents, index, rag_active

    chunks = chunk_text(text)
    embeddings = model.encode(chunks)

    documents = chunks
    rag_active = True   # 🔥 IMPORTANT

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings))

    return len(chunks)


def retrieve(query, k=5):
    global index, documents

    if index is None or len(documents) == 0:
        return []

    query_embedding = model.encode([query])
    distances, indices = index.search(np.array(query_embedding), k)

    results = []

    for i, dist in zip(indices[0], distances[0]):
        # 🔥 FILTER BAD MATCHES
        if dist < 1.5:  # lower = more similar
            results.append(documents[i])

    # 🔥 FALLBACK (VERY IMPORTANT)
    if not results:
        print("⚠️ No strong matches → returning top chunks anyway")
        results = [documents[i] for i in indices[0]]

    return results