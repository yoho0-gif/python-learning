
import re


def extract_answer_claims(answer: str) -> list[dict]:
    """
    從 AI 回答中擷取句子與引用 ID。

    例如：
    「每日正常工時不得超過 8 小時。[source_01]」

    會轉換成：
    {
        "claim": "每日正常工時不得超過 8 小時。",
        "citation_ids": ["source_01"]
    }
    """

    if not answer or not answer.strip():
        return []

    # 依照中文及英文常見句末符號切分
    sentences = re.split(r"(?<=[。！？!?])\s*|\n+", answer)

    answer_claims = []

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        # 擷取句子中的所有引用 ID
        citation_ids = re.findall(
            r"\[([A-Za-z0-9_-]+)\]",
            sentence
        )

        # 移除引用標記，保留主張文字
        claim = re.sub(
            r"\[([A-Za-z0-9_-]+)\]",
            "",
            sentence
        ).strip()

        if not claim:
            continue

        answer_claims.append({
            "claim": claim,
            "citation_ids": citation_ids,
        })

    return answer_claims


def evaluate_citation_validity(
    answer_claims: list[dict],
    retrieved_sources: list[dict],
) -> dict:
    """
    檢查答案引用的來源是否存在於本次檢索結果。

    注意：
    這只檢查引用 ID 是否有效，
    不代表來源內容一定支持答案。
    """

    valid_source_ids = {
        source["source_id"]
        for source in retrieved_sources
    }

    results = []

    for item in answer_claims:
        citation_ids = item.get("citation_ids", [])

        valid_citations = [
            source_id
            for source_id in citation_ids
            if source_id in valid_source_ids
        ]

        invalid_citations = [
            source_id
            for source_id in citation_ids
            if source_id not in valid_source_ids
        ]

        if not citation_ids:
            status = "missing"
        elif invalid_citations:
            status = "invalid"
        else:
            status = "valid"

        results.append({
            "claim": item["claim"],
            "citation_ids": citation_ids,
            "valid_citations": valid_citations,
            "invalid_citations": invalid_citations,
            "status": status,
        })

    total = len(results)

    valid_count = sum(
        item["status"] == "valid"
        for item in results
    )

    missing_count = sum(
        item["status"] == "missing"
        for item in results
    )

    invalid_count = sum(
        item["status"] == "invalid"
        for item in results
    )

    return {
        "total_claims": total,
        "valid_claims": valid_count,
        "missing_claims": missing_count,
        "invalid_claims": invalid_count,
        "citation_validity_score": (
            round(valid_count / total, 3)
            if total else None
        ),
        "results": results,
    }


if __name__ == "__main__":
    # 離線測試，不會呼叫 Gemini API

    retrieved_sources = [
        {
            "source_id": "source_01",
            "text": "勞工正常工作時間，每日不得超過八小時。",
        },
        {
            "source_id": "source_02",
            "text": "勞工正常工作時間，每週不得超過四十小時。",
        },
    ]

    answer = """
    依照勞動基準法，正常工作時間每日不得超過 8 小時。[source_01]
    每週正常工作時間不得超過 40 小時。[source_02]
    年假可以折算成現金。[source_99]
    雇主應提供員工免費午餐。
    """

    answer_claims = extract_answer_claims(answer)

    result = evaluate_citation_validity(
        answer_claims=answer_claims,
        retrieved_sources=retrieved_sources,
    )

    import json

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))
