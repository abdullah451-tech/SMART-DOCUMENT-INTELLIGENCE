import json
import numpy as np

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# 1. Load all document chunks
with open(
    "outputs/all_documents_chunks.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)


# 2. Load all document embeddings
embeddings = np.load(
    "outputs/all_documents_embeddings.npy"
)


# 3. Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# 4. Validate the index
if len(chunks) != embeddings.shape[0]:
    raise ValueError(
        "Number of chunks and embeddings does not match."
    )


# 5. Search across all documents
NAMES = {
    "echapter.pdf": "Economic Survey 2025-26",
    "FINAL ANNUAL REPORT ENGLISH with cover (2) (1).pdf": "Annual Report 2025-26",
}


def search_document(question):

    if not question or not question.strip():
        return []

    question_embedding = model.encode([question], convert_to_numpy=True)
    similarities = cosine_similarity(question_embedding, embeddings)[0]

    results = []

    # Go from the best match downwards until there are three
    for index in np.argsort(similarities)[::-1]:

        chunk = chunks[index]

        # Skip very short passages
        if len(chunk["text"].strip()) < 200:
            continue

        results.append({
            "source": NAMES.get(chunk["source"], chunk["source"]),
            "page": chunk["page"],
            "text": chunk["text"],
            "similarity": float(similarities[index])
        })

        if len(results) == 3:
            break

    return results

# 6. Confirm successful loading
print("Multi-document search engine loaded.")
print("Total chunks:", len(chunks))
print("Embedding shape:", embeddings.shape)
print(
    "PDF sources:",
    sorted(set(chunk["source"] for chunk in chunks))
)