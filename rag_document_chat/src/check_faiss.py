
import sys
from collections import Counter

sys.path.insert(0, "src")

from faiss_store import load_store

data = load_store()

if data is None:
    print("ERROR: FAISS index or chunks not found")

else:
    index, chunks = data

    print("FAISS index total:", index.ntotal)
    print("Chunks total:", len(chunks))

    print("\n===== SOURCE STATISTICS =====")

    sources = Counter(
        chunk.get("source", "UNKNOWN")
        for chunk in chunks
    )

    for source, count in sources.items():
        print(f"{source}: {count} chunks")

    print("\n===== ARTICLE STATISTICS =====")

    articles = Counter(
        chunk.get("article", "NO_ARTICLE")
        for chunk in chunks
    )

    for article, count in articles.items():
        print(f"{article}: {count} chunks")
