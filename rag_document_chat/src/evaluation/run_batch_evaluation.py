import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from embedding import create_embedding
from faiss_store import search, load_store
from gemini_client import ask_question

from evaluation.answer_relevance import evaluate_answer_relevance
from evaluation.faithfulness import evaluate_faithfulness
from evaluation.context_relevance import evaluate_retrieved_contexts
from evaluation.citation_evaluation import (extract_answer_claims,evaluate_citation_validity)
from evaluation.report_generator import save_evaluation_report

DATASET_PATH = Path(__file__).resolve().parent / "test_dataset.json"
REPORT_DIR = Path(__file__).resolve().parent / "reports"


def to_dict(result):
    """支援 dict 與 Pydantic 評估結果。"""
    if isinstance(result, dict):
        return result

    if hasattr(result, "model_dump"):
        return result.model_dump()

    return {}


def get_number(result, keys):
    """從評估結果中取得第一個可用的數字欄位。"""
    data = to_dict(result)

    for key in keys:
        value = data.get(key)

        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)

    return None


def load_test_dataset():
    """讀取並檢查測試資料。"""
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"找不到測試資料：{DATASET_PATH}"
        )

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list):
        raise ValueError("test_dataset.json 必須是 JSON 陣列")

    for index, item in enumerate(dataset, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"第 {index} 筆測試資料不是物件")

        if not item.get("question"):
            raise ValueError(f"第 {index} 筆缺少 question")

        if not item.get("expected_answer"):
            raise ValueError(f"第 {index} 筆缺少 expected_answer")

    return dataset



def evaluate_one_case(test_case, index, faiss_index, chunks):
    """執行單筆測試。"""
    question = test_case["question"]
    expected_answer = test_case["expected_answer"]

    result = {
        "question": question,
        "expected_answer": expected_answer,
        "source": test_case.get("source"),
        "answer": None,
        "retrieved_sources": [],
        "answer_relevance": None,
        "faithfulness": None,
        "context_relevance": None,
        "citation_validity": None,
        "citation_evaluation": None,
        "errors": {},
    }

    print(f"\n[{index}] {question}")

    # 1. 建立問題向量
    try:
        query_embedding = create_embedding(question)

        if query_embedding is None:
            raise RuntimeError("create_embedding() 回傳 None")

    except Exception as exc:
        result["errors"]["retrieval"] = str(exc)
        print(f"  檢索前處理失敗：{exc}")
        return result

    
    # 2. 使用現有 FAISS 搜尋
    try:
        retrieved = search(
            faiss_index,
            chunks,
            query_embedding,
            top_k=3,
        )

        if not retrieved:
            raise RuntimeError("沒有檢索到相關文件")

        context_parts = []
        retrieved_sources = []

        for source_index, item in enumerate(retrieved, start=1):
            chunk = item["chunk"]
            source_id = f"source_{source_index:02d}"

            retrieved_sources.append({
                "source_id": source_id,
                "source": chunk["source"],
                "text": chunk["text"],
            })

            context_parts.append(
                f"""
來源 ID：[{source_id}]
原始文件：{chunk['source']}
文件內容：
{chunk['text']}
"""
            )

        context = "\n\n".join(context_parts)

        # 將本次檢索結果保存到測試結果
        result["retrieved_sources"] = retrieved_sources

        # Context Relevance 評估需要的純文字列表
        contexts = [
            source["text"]
            for source in retrieved_sources
        ]

    except Exception as exc:
        result["errors"]["retrieval"] = str(exc)
        print(f"  檢索失敗：{exc}")
        return result

    # 3. 使用現有 Gemini RAG 生成答案
    try:
        answer = ask_question(
            question=question,
            context_text=context,
            conversation_history=[],
        )

        if not answer or not answer.strip():
            raise RuntimeError("生成的答案是空白")

        result["answer"] = answer
        print(f"  回答：{answer[:120]}...")

    except Exception as exc:
        result["errors"]["generation"] = str(exc)
        print(f"  生成失敗：{exc}")
        return result

    # 4. 評估回答相關性
    try:
        relevance = evaluate_answer_relevance(
            question=question,
            answer=answer,
        )

        result["answer_relevance"] = get_number(
            relevance,
            ["score", "relevance_score"],
        )

    except Exception as exc:
        result["errors"]["answer_relevance"] = str(exc)
        print(f"  回答相關性評估失敗：{exc}")

    # 5. 評估回答忠實度
    try:
        faithfulness = evaluate_faithfulness(
            question=question,
            context=context,
            answer=answer,
        )

        result["faithfulness"] = get_number(
            faithfulness,
            ["faithfulness_score"],
        )

    except Exception as exc:
        result["errors"]["faithfulness"] = str(exc)
        print(f"  忠實度評估失敗：{exc}")

    # 6. 評估檢索內容相關性
    try:
        context_result = evaluate_retrieved_contexts(
            question=question,
            contexts=contexts,
        )

        result["context_relevance"] = get_number(
            context_result,
            [
                "normalized_score",
                "context_relevance_score",
                "average_normalized_score",
                "score",
            ],
        )

    except Exception as exc:
        result["errors"]["context_relevance"] = str(exc)
        print(f"  檢索內容相關性評估失敗：{exc}")

    
    # 7. 評估引用 ID 有效性
    try:
        # 從 Gemini 回答中擷取主張與引用 ID
        answer_claims = extract_answer_claims(answer)

        # 檢查引用 ID 是否存在於本次檢索結果
        citation_result = evaluate_citation_validity(
            answer_claims=answer_claims,
            retrieved_sources=retrieved_sources,
        )

        # 保存完整評估細節
        result["citation_evaluation"] = citation_result

        # 保存分數，供 report_generator 統計
        result["citation_validity"] = get_number(
            citation_result,
            ["citation_validity_score"],
        )

        print(
            "  引用有效率："
            f"{result['citation_validity']}"
        )
        print(
            "  引用主張數："
            f"{citation_result['total_claims']}"
        )
        print(
            "  有效引用："
            f"{citation_result['valid_claims']}"
        )
        print(
            "  缺少引用："
            f"{citation_result['missing_claims']}"
        )
        print(
            "  無效引用："
            f"{citation_result['invalid_claims']}"
        )

    except Exception as exc:
        result["errors"]["citation_validity"] = str(exc)
        print(f"  引用評估失敗：{exc}")


    return result



def main():
    print("=" * 60)
    print("RAG Batch Evaluation")
    print("=" * 60)

    dataset = load_test_dataset()
    print(f"測試案例數：{len(dataset)}")

    store = load_store()

    if store is None:
        raise RuntimeError(
            "FAISS Store 載入失敗，請先確認索引已建立"
        )

    faiss_index, chunks = store
    all_results = []

    for index, test_case in enumerate(dataset, start=1):
        try:
            result = evaluate_one_case(
                test_case=test_case,
                index=index,
                faiss_index=faiss_index,
                chunks=chunks,
            )

        except Exception as exc:
            # 保護整個批次，避免單題的非預期錯誤中斷後續案例
            result = {
                "question": test_case["question"],
                "expected_answer": test_case["expected_answer"],
                "source": test_case.get("source"),
                "answer": None,
                "retrieved_sources": [],
                "answer_relevance": None,
                "faithfulness": None,
                "context_relevance": None,
                "citation_validity": None,
                "citation_evaluation": None,
                "errors": {"unexpected": str(exc)},
            }

        all_results.append(result)

    report = save_evaluation_report(
        results=all_results,
        output_dir=str(REPORT_DIR),
    )

    print("\n" + "=" * 60)
    print("批次評估完成")
    print("=" * 60)
    print(json.dumps(
        report["summary"],
        ensure_ascii=False,
        indent=2,
    ))
    print(f"\nJSON 報告：{report['json_path']}")
    print(f"Markdown 報告：{report['markdown_path']}")

    failed_cases = sum(
        bool(item.get("errors"))
        for item in all_results
    )
    print(f"含錯誤的案例：{failed_cases}/{len(all_results)}")


if __name__ == "__main__":
    main()
