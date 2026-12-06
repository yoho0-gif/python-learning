
import json
from datetime import datetime
from pathlib import Path
from statistics import mean
from evaluation.citation_evaluation import (
    extract_answer_claims,
    evaluate_citation_validity,
)


def get_compatible_citation_evaluation(item: dict):
    """
    取得引用評估結果，兼容新版與舊版資料。

    新版：直接使用原本的 citation_evaluation。
    舊版：使用既有 answer 和 retrieved_sources 離線重新分析。

    不修改原始 item。
    """

    # 1. 新版資料：直接使用已儲存的評估明細
    citation_data = item.get("citation_evaluation")

    if isinstance(citation_data, dict):
        return citation_data, "current"

    # 2. 舊版資料：確認是否有答案
    answer = item.get("answer")

    if not isinstance(answer, str) or not answer.strip():
        return None, "legacy_unavailable"

    # 3. 確認是否有檢索來源
    retrieved_sources = item.get("retrieved_sources")

    if not isinstance(retrieved_sources, list) or not retrieved_sources:
        return None, "legacy_unavailable"

    # 4. 確認來源資料格式正確
    valid_sources = [
        source
        for source in retrieved_sources
        if isinstance(source, dict)
        and isinstance(source.get("source_id"), str)
        and source["source_id"].strip()
    ]

    if not valid_sources:
        return None, "legacy_unavailable"

    try:
        # 5. 離線擷取答案主張
        answer_claims = extract_answer_claims(answer)

        # 沒有擷取到主張，不能假設引用有效
        if not answer_claims:
            return None, "legacy_unavailable"

        # 6. 重新檢查引用 ID
        citation_result = evaluate_citation_validity(
            answer_claims=answer_claims,
            retrieved_sources=valid_sources,
        )

        return citation_result, "legacy_reconstructed"

    except Exception:
        return None, "legacy_unavailable"


def calculate_summary(results: list[dict]) -> dict:
    """統計批次評估結果，兼容新版與舊版引用資料。"""

    metric_names = [
        "answer_relevance",
        "faithfulness",
        "context_relevance",
        "citation_validity",
    ]

    summary = {
        "total_cases": len(results),
        "metrics": {},
        "citation_summary": {
            # 新舊資料分類
            "current_cases": 0,
            "legacy_cases": 0,
            "legacy_reconstructed_cases": 0,
            "legacy_unavailable_cases": 0,

            # 有成功取得引用分析結果的案例數
            "evaluated_cases": 0,

            # 所有可分析案例的主張統計
            "total_claims": 0,
            "valid_claims": 0,
            "invalid_claims": 0,
            "missing_claims": 0,
            "citation_validity_score": None,

            # 新版資料的主張統計
            "current_total_claims": 0,
            "current_valid_claims": 0,
            "current_invalid_claims": 0,
            "current_missing_claims": 0,
            "current_citation_validity_score": None,

            # 舊版重建資料的主張統計
            "legacy_total_claims": 0,
            "legacy_valid_claims": 0,
            "legacy_invalid_claims": 0,
            "legacy_missing_claims": 0,
            "legacy_citation_validity_score": None,
        },
    }

    # 1. 計算四項評估指標的平均分數
    for metric in metric_names:
        scores = []

        for item in results:
            score = item.get(metric)

            if (
                isinstance(score, (int, float))
                and not isinstance(score, bool)
            ):
                scores.append(float(score))

        summary["metrics"][metric] = {
            "evaluated_cases": len(scores),
            "average_score": (
                round(mean(scores), 3) if scores else None
            ),
        }

    # 2. 統計新版與舊版引用資料
    citation_summary = summary["citation_summary"]

    def add_claim_statistics(citation_data, prefix=""):
        """將引用分析結果累加到指定統計欄位。"""

        claim_results = citation_data.get("results", [])

        if not isinstance(claim_results, list):
            return

        for claim in claim_results:
            if not isinstance(claim, dict):
                continue

            status = claim.get("status")

            citation_summary[f"{prefix}total_claims"] += 1

            if status == "valid":
                citation_summary[f"{prefix}valid_claims"] += 1

            elif status == "invalid":
                citation_summary[f"{prefix}invalid_claims"] += 1

            elif status == "missing":
                citation_summary[f"{prefix}missing_claims"] += 1

            else:
                # 不認識的狀態不納入統計
                citation_summary[f"{prefix}total_claims"] -= 1

    for item in results:

        # 取得新版或舊版相容分析結果
        citation_data, version = get_compatible_citation_evaluation(item)

        if version == "current":
            citation_summary["current_cases"] += 1

            if isinstance(citation_data, dict):
                citation_summary["evaluated_cases"] += 1
                add_claim_statistics(citation_data, "current_")

        elif version == "legacy_reconstructed":
            citation_summary["legacy_cases"] += 1
            citation_summary["legacy_reconstructed_cases"] += 1

            if isinstance(citation_data, dict):
                citation_summary["evaluated_cases"] += 1
                add_claim_statistics(citation_data, "legacy_")

        else:
            citation_summary["legacy_cases"] += 1
            citation_summary["legacy_unavailable_cases"] += 1

    # 3. 計算新舊資料各自的引用有效率
    current_total = citation_summary["current_total_claims"]
    current_valid = citation_summary["current_valid_claims"]

    legacy_total = citation_summary["legacy_total_claims"]
    legacy_valid = citation_summary["legacy_valid_claims"]

    citation_summary["current_citation_validity_score"] = (
        round(current_valid / current_total, 3)
        if current_total > 0 else None
    )

    citation_summary["legacy_citation_validity_score"] = (
        round(legacy_valid / legacy_total, 3)
        if legacy_total > 0 else None
    )

    # 4. 計算合併後的引用統計
    for key in [
        "total_claims",
        "valid_claims",
        "invalid_claims",
        "missing_claims",
    ]:
        citation_summary[key] = (
            citation_summary[f"current_{key}"]
            + citation_summary[f"legacy_{key}"]
        )

    total_claims = citation_summary["total_claims"]
    valid_claims = citation_summary["valid_claims"]

    citation_summary["citation_validity_score"] = (
        round(valid_claims / total_claims, 3)
        if total_claims > 0 else None
    )

    return summary


def generate_markdown_report(
    results: list[dict],
    summary: dict,
) -> str:
    """產生兼容新版與舊版資料的 Markdown 報告。"""

    lines = [
        "# RAG Evaluation Report",
        "",
        f"- 評估時間：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 測試案例數：{summary['total_cases']}",
        "",
        "## 評估指標總覽",
        "",
        "| 指標 | 有效案例數 | 平均分數 |",
        "|---|---:|---:|",
    ]

    metric_labels = {
        "answer_relevance": "回答相關性",
        "faithfulness": "回答忠實度",
        "context_relevance": "檢索內容相關性",
        "citation_validity": "引用有效性（原始每題分數）",
    }

    for metric, label in metric_labels.items():
        data = summary["metrics"][metric]
        score = data["average_score"]

        score_text = (
            f"{score:.3f}" if score is not None else "N/A"
        )

        lines.append(
            f"| {label} | {data['evaluated_cases']} | {score_text} |"
        )

    # 引用統計
    citation = summary["citation_summary"]

    def format_score(value):
        return f"{value:.3f}" if value is not None else "N/A"

    lines.extend([
        "",
        "## 引用品質統計",
        "",
        "### 資料版本統計",
        "",
        f"- 新版資料案例數：{citation['current_cases']}",
        f"- 舊版資料案例數：{citation['legacy_cases']}",
        f"- 舊版成功重建案例數：{citation['legacy_reconstructed_cases']}",
        f"- 舊版無法重建案例數：{citation['legacy_unavailable_cases']}",
        f"- 成功取得引用分析的案例數：{citation['evaluated_cases']}",
        "",
        "### 新版資料引用統計",
        "",
        f"- 主張總數：{citation['current_total_claims']}",
        f"- 有效引用：{citation['current_valid_claims']}",
        f"- 無效引用：{citation['current_invalid_claims']}",
        f"- 缺少引用：{citation['current_missing_claims']}",
        f"- 引用有效率：{format_score(citation['current_citation_validity_score'])}",
        "",
        "### 舊版資料離線重建統計",
        "",
        f"- 主張總數：{citation['legacy_total_claims']}",
        f"- 有效引用：{citation['legacy_valid_claims']}",
        f"- 無效引用：{citation['legacy_invalid_claims']}",
        f"- 缺少引用：{citation['legacy_missing_claims']}",
        f"- 引用有效率：{format_score(citation['legacy_citation_validity_score'])}",
        "",
        "### 新舊資料合併統計",
        "",
        f"- 主張總數：{citation['total_claims']}",
        f"- 有效引用：{citation['valid_claims']}",
        f"- 無效引用：{citation['invalid_claims']}",
        f"- 缺少引用：{citation['missing_claims']}",
        f"- 合併引用有效率：{format_score(citation['citation_validity_score'])}",
        "",
        "> 注意：新版資料使用原始引用評估結果；舊版資料使用保存的答案與檢索來源進行離線重建。兩者的分析來源不同。",
        "",
        "> 引用有效只代表引用 ID 存在於本次檢索結果，不代表來源內容一定支持該主張。缺少引用也不代表答案內容錯誤。",
        "",
        "## 個別案例",
        "",
    ])

    # 個別案例
    for index, item in enumerate(results, start=1):
        question = item.get("question", "未提供問題")

        citation_data, version = get_compatible_citation_evaluation(item)

        if version == "current":
            version_label = "目前評估資料（新版）"
        elif version == "legacy_reconstructed":
            version_label = "舊資料離線重建"
        else:
            version_label = "舊資料缺少必要欄位，無法重建"

        lines.extend([
            f"### 案例 {index}",
            "",
            f"- 問題：{question}",
            f"- 引用資料類型：{version_label}",
        ])

        # 顯示一般評估分數
        for metric, label in metric_labels.items():
            score = item.get(metric)
            score_text = str(score) if score is not None else "N/A"
            lines.append(f"- {label}：{score_text}")

        # 顯示引用評估明細
        if isinstance(citation_data, dict):
            lines.extend([
                "",
                "**引用評估明細**",
                "",
                f"- 主張總數：{citation_data.get('total_claims', 0)}",
                f"- 有效引用：{citation_data.get('valid_claims', 0)}",
                f"- 無效引用：{citation_data.get('invalid_claims', 0)}",
                f"- 缺少引用：{citation_data.get('missing_claims', 0)}",
                "",
            ])

            claim_results = citation_data.get("results", [])

            for claim_index, claim in enumerate(
                claim_results,
                start=1,
            ):
                if not isinstance(claim, dict):
                    continue

                claim_text = claim.get("claim", "未提供主張")
                citation_ids = claim.get("citation_ids", [])
                valid_ids = claim.get("valid_citations", [])
                invalid_ids = claim.get("invalid_citations", [])
                status = claim.get("status", "unknown")

                lines.extend([
                    f"{claim_index}. 主張：{claim_text}",
                    f"   - 狀態：{status}",
                    f"   - 引用 ID：{citation_ids or '無'}",
                ])

                if valid_ids:
                    lines.append(f"   - 有效 ID：{valid_ids}")

                if invalid_ids:
                    lines.append(f"   - 無效 ID：{invalid_ids}")

                lines.append("")

        else:
            lines.extend([
                "",
                "此案例沒有足夠資料進行引用分析。",
                "",
            ])

        # 顯示錯誤資訊
        errors = item.get("errors") or {}
        error = item.get("error")

        if error:
            lines.append(f"- 錯誤：{error}")

        if isinstance(errors, dict):
            for metric, message in errors.items():
                lines.append(f"- {metric} 錯誤：{message}")

        lines.append("")

    return "\n".join(lines)


def save_evaluation_report(
    results: list[dict],
    output_dir: str = "evaluation/reports",
    save_json: bool = True,
) -> dict:
    """輸出 JSON 原始結果與 Markdown 報告。"""

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 重新計算統計，兼容新舊資料
    summary = calculate_summary(results)

    # 產生 Markdown
    markdown_report = generate_markdown_report(
        results,
        summary,
    )

    markdown_path = output_path / "evaluation_report.md"

    markdown_path.write_text(
        markdown_report,
        encoding="utf-8",
    )

    json_path = None

    # 只有明確允許時才寫入 JSON
    if save_json:
        payload = {
            "summary": summary,
            "results": results,
        }

        json_path = output_path / "evaluation_results.json"

        json_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    return {
        "summary": summary,
        "json_path": str(json_path) if json_path else None,
        "markdown_path": str(markdown_path),
    }

if __name__ == "__main__":

    # 1. 定義正式報告資料夾
    report_dir = Path(__file__).resolve().parent / "reports"

    # 2. 讀取原始評估 JSON
    results_path = report_dir / "evaluation_results.json"

    with open(results_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 3. 兼容兩種 JSON 格式
    # 格式 A：直接存放 list
    # 格式 B：{"summary": ..., "results": [...]}
    if isinstance(data, list):
        results = data

    elif isinstance(data, dict) and isinstance(data.get("results"), list):
        results = data["results"]

    else:
        raise ValueError(
            "evaluation_results.json 格式不正確，找不到 results 資料。"
        )

    # 4. 只更新 Markdown，不覆蓋原始 JSON
    report_info = save_evaluation_report(
        results=results,
        output_dir=str(report_dir),
        save_json=False,
    )

    print("\n報告產生完成！")
    print("Markdown 路徑：", report_info["markdown_path"])
    print("JSON 原始資料未修改。")

    print("\n引用統計：")
    print(json.dumps(
        report_info["summary"]["citation_summary"],
        ensure_ascii=False,
        indent=2,
    ))