import hashlib
import json
import os

import fitz
import numpy as np
from sentence_transformers import SentenceTransformer


def build_index(folder="documents"):
    chunks, seen = [], set()

    for filename in sorted(os.listdir(folder)):
        if not filename.lower().endswith(".pdf"):
            continue

        path = os.path.join(folder, filename)

        # Skiping duplicate copies of the same PDF
        with open(path, "rb") as file:
            file_hash = hashlib.sha256(file.read()).hexdigest()
        if file_hash in seen:
            continue
        seen.add(file_hash)

        print("Processing:", filename)

        with fitz.open(path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text().strip()

                # 1,000 character chunks that overlap by 200
                for start in range(0, len(text), 800):
                    chunk = text[start:start + 1000]
                    if chunk.strip():
                        chunks.append({"source": filename,
                                       "page": page_number,
                                       "text": chunk})

    if not chunks:
        raise SystemExit("No text found in any PDF.")

    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode([c["text"] for c in chunks],
                              show_progress_bar=True)

    with open("all_documents_chunks.json", "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)
    np.save("all_documents_embeddings.npy", embeddings)

    print("Saved chunks:", len(chunks))


if __name__ == "__main__":
    build_index()
