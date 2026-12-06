
def normalize_article(article):
    """移除法條名稱中的空白，方便比對。"""
    return "".join(str(article).split())


def normalize_text(text):
    """正規化文字，方便檢查完全重複的 Chunk。"""
    return " ".join(str(text).split())


def is_relevant_chunk(chunk, expected_source, expected_article):
    """
    判斷 Chunk 是否屬於指定來源與目標法條。

    注意：這裡判斷的是目標法條是否命中，
    不代表已完成語義相關性判斷。
    """
    actual_source = chunk.get("source", "")
    actual_article = normalize_article(chunk.get("article", ""))
    target_article = normalize_article(expected_article)

    return (
        actual_source == expected_source
        and actual_article == target_article
    )


def evaluate_retrieval(retrieved, expected_source, expected_article):
    """計算 Hit、MRR 與目標法條 Precision@K。"""

    relevant_count = 0
    first_relevant_rank = None

    for rank, item in enumerate(retrieved, start=1):
        chunk = item["chunk"]

        if is_relevant_chunk(
            chunk,
            expected_source,
            expected_article
        ):
            relevant_count += 1

            if first_relevant_rank is None:
                first_relevant_rank = rank

    hit = first_relevant_rank is not None

    reciprocal_rank = (
        1 / first_relevant_rank
        if hit
        else 0.0
    )

    k = len(retrieved)

    precision_at_k = (
        relevant_count / k
        if k > 0
        else 0.0
    )

    return {
        "hit": hit,
        "reciprocal_rank": reciprocal_rank,
        "first_relevant_rank": first_relevant_rank,
        "relevant_count": relevant_count,
        "retrieved_count": k,
        "precision_at_k": precision_at_k
    }


def analyze_duplicates(retrieved):
    """計算檢索結果中的完全重複文字比例。"""

    texts = [
        normalize_text(item["chunk"].get("text", ""))
        for item in retrieved
    ]

    if not texts:
        return {
            "total_chunks": 0,
            "unique_chunks": 0,
            "duplicate_count": 0,
            "duplicate_rate": 0.0
        }

    unique_texts = set(texts)
    duplicate_count = len(texts) - len(unique_texts)

    return {
        "total_chunks": len(texts),
        "unique_chunks": len(unique_texts),
        "duplicate_count": duplicate_count,
        "duplicate_rate": duplicate_count / len(texts)
    }


def analyze_source_distribution(retrieved):
    """統計檢索結果來自各文件的數量與比例。"""

    distribution = {}

    for item in retrieved:
        source = item["chunk"].get("source", "Unknown")
        distribution[source] = distribution.get(source, 0) + 1

    total = len(retrieved)

    return {
        source: {
            "count": count,
            "ratio": count / total if total > 0 else 0.0
        }
        for source, count in distribution.items()
    }
