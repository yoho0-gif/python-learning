
import sys

sys.path.insert(0, "src")

from faiss_store import load_store

data = load_store()

if data is None:
    print("FAISS data not found")
    raise SystemExit

index, chunks = data

target_articles = {
    "第24條",
    "第30條",
    "第36條",
    "第38條",
    "第16條"
}

print("===== TARGET ARTICLE CHECK =====")

for target in target_articles:
    print(f"\nTarget: {target}")

    found = False

    for chunk in chunks:
        if chunk.get("source") != "Labor_Standards_Act.pdf":
            continue

        article = chunk.get("article", "")

        # Remove spaces for preliminary comparison
        normalized_article = str(article).replace(" ", "")

        if normalized_article == target:
            found = True

            print("Article:", article)
            print("Source:", chunk.get("source"))
            print("Text:", chunk.get("text", "")[:200])
            print("-" * 50)

    if not found:
        print("No exact metadata match found")
