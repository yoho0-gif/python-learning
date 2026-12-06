
import json
from pathlib import Path
from statistics import mean


BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "reports" / "evaluation_results.json"
OUTPUT_PATH = BASE_DIR / "reports" / "quality_analysis.md"

# 暫定品質門檻，可依測試結果調整
GOOD_THRESHOLD = 0.80
WARNING_THRESHOLD = 0.60


METRIC_LABELS = {
    "answer_relevance": "回答相關性",
    "faithfulness": "回答忠實度",
    "context_relevance": "檢索內容相關性",
    "citation_validity": "引用有效性",
}


def load_results():
    """讀取 Day 39 的批次評估結果。"""

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"找不到評估結果：{INPUT_PATH}\n"
            "請先執行 Day 39 的批次評估器。"
        )

    with INPUT_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or not isinstance(
        data.get("results"), list
    ):
        raise ValueError(
            "evaluation_results.json 格式不正確，"
            "預期需要包含 results 陣列。"
        )

    return data["results"]


def normalize_score(metric, value):
    """將不同指標轉換成 0～1。"""

    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None

    if metric == "answer_relevance":
        return max(0.0, min(float(value) / 5, 1.0))

    return max(0.0, min(float(value), 1.0))


def classify_score(score):
    """判斷指標品質。"""

    if score is None:
        return "未評估"

    if score >= GOOD_THRESHOLD:
        return "良好"

    if score >= WARNING_THRESHOLD:
        return "需要改善"

    return "優先改善"


def analyze_metrics(results):
    """計算各指標的平均標準化分數。"""

    analysis = {}

    for metric, label in METRIC_LABELS.items():
        scores = []

        for item in results:
            score = normalize_score(
                metric,
                item.get(metric),
            )

            if score is not None:
                scores.append(score)

        average_score = mean(scores) if scores else None

        analysis[metric] = {
            "label": label,
            "evaluated_cases": len(scores),
            "average_score": (
                round(average_score, 3)
                if average_score is not None
                else None
            ),
            "status": classify_score(average_score),
        }

    return analysis


def diagnose_case(item):
    """針對單一測試案例提出診斷。"""

    issues = []
    errors = item.get("errors") or {}

    if not isinstance(errors, dict):
        errors = {"unknown": str(errors)}

    if errors.get("retrieval") or not item.get("retrieved_sources"):
        issues.append(
            "檢索失敗或沒有檢索來源，請先檢查 Embedding 與 FAISS。"
        )

    context_score = normalize_score(
        "context_relevance",
        item.get("context_relevance"),
    )

    faithfulness_score = normalize_score(
        "faithfulness",
        item.get("faithfulness"),
    )

    relevance_score = normalize_score(
        "answer_relevance",
        item.get("answer_relevance"),
    )

    citation_score = normalize_score(
        "citation_validity",
        item.get("citation_validity"),
    )

    if context_score is not None and context_score < WARNING_THRESHOLD:
        issues.append(
            "檢索內容相關性偏低，優先檢查文件切塊、"
            "Embedding 與 top_k。"
        )

    if faithfulness_score is not None and faithfulness_score < WARNING_THRESHOLD:
        issues.append(
            "回答忠實度偏低，檢查 Prompt 是否要求"
            "只能依據檢索內容回答。"
        )

    if relevance_score is not None and relevance_score < WARNING_THRESHOLD:
        issues.append(
            "回答相關性偏低，檢查問題理解與生成 Prompt。"
        )

    if citation_score is not None and citation_score < WARNING_THRESHOLD:
        answer = item.get("answer") or ""

        if "[" not in answer or "]" not in answer:
            issues.append(
                "回答可能沒有輸出引用標記，"
                "請檢查引用格式與來源 ID 傳遞。"
            )
        else:
            issues.append(
                "引用有效性偏低，檢查引用 ID 是否存在於檢索來源。"
            )

    if errors:
        for metric, message in errors.items():
            issues.append(f"{metric} 評估錯誤：{message}")

    if not issues:
        has_scores = any(
            item.get(metric) is not None
            for metric in METRIC_LABELS
        )

        if has_scores:
            issues.append("目前沒有觸發低分或錯誤警示。")
        else:
            issues.append(
                "目前沒有可用評估分數，請確認模型評估是否成功。"
            )

    return issues


def generate_report(results, analysis):
    """產生品質分析 Markdown。"""

    lines = [
        "# RAG Quality Analysis",
        "",
        f"- 測試案例數：{len(results)}",
        "",
        "## 一、整體品質分析",
        "",
        "| 評估指標 | 有效案例數 | 平均標準化分數 | 狀態 |",
        "|---|---:|---:|---|",
    ]

    for metric, data in analysis.items():
        score = data["average_score"]
        score_text = (
            f"{score:.3f}"
            if score is not None
            else "N/A"
        )

        lines.append(
            f"| {data['label']} | "
            f"{data['evaluated_cases']} | "
            f"{score_text} | {data['status']} |"
        )

    # 找出平均分數最低的已評估指標
    evaluated = {
        key: value
        for key, value in analysis.items()
        if value["average_score"] is not None
    }

    lines.extend([
        "",
        "## 二、最需要改善的指標",
        "",
    ])

    if evaluated:
        weakest = min(
            evaluated,
            key=lambda key: evaluated[key]["average_score"],
        )

        lines.append(
            f"- 最低分指標：{evaluated[weakest]['label']}"
        )
        lines.append(
            f"- 平均分數：{evaluated[weakest]['average_score']:.3f}"
        )
        lines.append(
            f"- 狀態：{evaluated[weakest]['status']}"
        )
    else:
        lines.append(
            "- 沒有足夠的有效分數，暫時無法判斷。"
        )

    lines.extend([
        "",
        "## 三、個別案例診斷",
        "",
    ])

    for index, item in enumerate(results, start=1):
        question = item.get("question", "未提供問題")

        lines.extend([
            f"### 案例 {index}",
            "",
            f"**問題：** {question}",
            "",
            "**診斷：**",
        ])

        for issue in diagnose_case(item):
            lines.append(f"- {issue}")

        lines.append("")

    lines.extend([
        "## 四、改善建議",
        "",
        "1. 若檢索相關性偏低：檢查文件切塊、Embedding、"
        "檢索排序與 top_k。",
        "2. 若回答忠實度偏低：改善 RAG Prompt，"
        "限制回答只能使用檢索內容。",
        "3. 若回答相關性偏低：檢查問題是否完整傳入生成器，"
        "並調整回答指示。",
        "4. 若引用有效性偏低：統一來源 ID 格式，"
        "並要求生成答案附上引用標記。",
        "",
        "> 注意：分析結果是初步診斷，不代表已經證明問題的根本原因。",
    ])

    return "\n".join(lines)


def main():
    print("=" * 55)
    print("RAG Quality Analysis")
    print("=" * 55)

    results = load_results()
    analysis = analyze_metrics(results)

    report = generate_report(results, analysis)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_PATH.write_text(
        report,
        encoding="utf-8",
    )

    print("\n整體品質分析：")

    for metric, data in analysis.items():
        print(
            f"{data['label']}: "
            f"{data['average_score']} "
            f"({data['status']})"
        )

    print(f"\n分析報告已產生：{OUTPUT_PATH}")


if __name__ == "__main__":
    main()
