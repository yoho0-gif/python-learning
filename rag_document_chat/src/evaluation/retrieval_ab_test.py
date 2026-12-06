
import json
import sys

from pathlib import Path
from datetime import datetime
from statistics import mean

# Add src directory to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from embedding import create_embedding
from faiss_store import load_store, search

from evaluation.retrieval_metrics import (
    evaluate_retrieval,
    analyze_duplicates,
    analyze_source_distribution
)


# =====================================
# Paths
# =====================================

EVALUATION_DIR = Path(__file__).resolve().parent

DATASET_PATH = EVALUATION_DIR / "retrieval_test_dataset.json"

REPORT_DIR = EVALUATION_DIR / "ab_test_reports"

JSON_REPORT_PATH = REPORT_DIR / "ab_test_results.json"

MARKDOWN_REPORT_PATH = REPORT_DIR / "ab_test_report.md"


# =====================================
# Experiment settings
# =====================================

EXPERIMENTS = {
    "A": 3,
    "B": 5
}


# =====================================
# Load dataset
# =====================================

def load_dataset():

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


# =====================================
# Run one experiment
# =====================================

def run_experiment(index, chunks, test_cases, top_k):

    results = []

    for case in test_cases:

        question = case["question"]

        expected_source = case["expected_source"]

        expected_article = case["expected_article"]

        print(f"\nQuestion: {question}")
        print(f"Testing top_k={top_k}")

        # Create embedding only once per question
        query_embedding = create_embedding(question)

        # Retrieve chunks
        retrieved = search(
            index=index,
            chunks=chunks,
            query_embedding=query_embedding,
            top_k=top_k
        )

        # Evaluate retrieval
        metrics = evaluate_retrieval(
            retrieved=retrieved,
            expected_source=expected_source,
            expected_article=expected_article
        )

        duplicate_analysis = analyze_duplicates(retrieved)
        source_distribution = analyze_source_distribution(retrieved)

        retrieved_items = []

        for rank, item in enumerate(retrieved, start=1):

            chunk = item["chunk"]

            retrieved_items.append({
                "rank": rank,
                "source": chunk.get("source"),
                "article": chunk.get("article"),
                "distance": item.get("distance")
            })

        result = {
            "question": question,
            "expected_source": expected_source,
            "expected_article": expected_article,
            "top_k": top_k,
            "hit": metrics["hit"],
            "reciprocal_rank": metrics["reciprocal_rank"],
            "first_relevant_rank": metrics["first_relevant_rank"],
            "retrieved_count": len(retrieved_items),
            "retrieved_items": retrieved_items
        }

        results.append(result)

        print("Hit:", metrics["hit"])
        print("First relevant rank:", metrics["first_relevant_rank"])
        print("Reciprocal rank:", metrics["reciprocal_rank"])

    return results


# =====================================
# Calculate summary
# =====================================


def calculate_summary(results):
    total_cases = len(results)

    if total_cases == 0:
        return {
            "total_cases": 0,
            "hit_rate": 0.0,
            "mrr": 0.0,
            "average_retrieved_chunks": 0.0,
            "average_precision": 0.0,
            "average_duplicate_rate": 0.0,
            "source_distribution": {}
        }

    hit_rate = sum(
        item["metrics"]["hit"]
        for item in results
    ) / total_cases

    mrr = sum(
        item["metrics"]["reciprocal_rank"]
        for item in results
    ) / total_cases

    average_retrieved_chunks = sum(
        item["metrics"]["retrieved_count"]
        for item in results
    ) / total_cases

    average_precision = sum(
        item["metrics"]["precision_at_k"]
        for item in results
    ) / total_cases

    average_duplicate_rate = sum(
        item["duplicate_analysis"]["duplicate_rate"]
        for item in results
    ) / total_cases

    source_distribution = {}

    for item in results:
        for source, data in item["source_distribution"].items():
            if source not in source_distribution:
                source_distribution[source] = {
                    "count": 0,
                    "total_ratio": 0.0
                }

            source_distribution[source]["count"] += data["count"]
            source_distribution[source]["total_ratio"] += data["ratio"]

    for source, data in source_distribution.items():
        data["average_ratio"] = data["total_ratio"] / total_cases
        del data["total_ratio"]

    return {
        "total_cases": total_cases,
        "hit_rate": hit_rate,
        "mrr": mrr,
        "average_retrieved_chunks": average_retrieved_chunks,
        "average_precision": average_precision,
        "average_duplicate_rate": average_duplicate_rate,
        "source_distribution": source_distribution
    }

# =====================================
# Generate Markdown report
# =====================================



def generate_markdown_report(report):

    lines = []

    lines.append("# RAG Retrieval A/B Testing Report")
    lines.append("")

    lines.append(f"Generated: {report['generated_at']}")
    lines.append(f"Total test cases: {report['total_cases']}")
    lines.append("")

    # =====================================
    # Experiment Summary
    # =====================================

    lines.append("## 1. Experiment Summary")
    lines.append("")

    lines.append("| Metric | A: Top 3 | B: Top 5 |")
    lines.append("|---|---:|---:|")

    summary_metrics = [
        ("Hit Rate", "hit_rate", True),
        ("MRR", "mrr", False),
        ("Average Retrieved Chunks", "average_retrieved_chunks", False),
        ("Average Precision@K", "average_precision", True),
        ("Average Duplicate Rate", "average_duplicate_rate", True)
    ]

    for label, metric, is_percentage in summary_metrics:

        a_value = report["experiments"]["A"]["summary"][metric]
        b_value = report["experiments"]["B"]["summary"][metric]

        if is_percentage:
            a_value = f"{a_value:.2%}"
            b_value = f"{b_value:.2%}"
        else:
            a_value = f"{a_value:.3f}"
            b_value = f"{b_value:.3f}"

        lines.append(
            f"| {label} | {a_value} | {b_value} |"
        )

    lines.append("")

    # =====================================
    # Source Distribution
    # =====================================

    lines.append("## 2. Source Distribution")
    lines.append("")

    for group in ["A", "B"]:

        experiment = report["experiments"][group]
        summary = experiment["summary"]

        lines.append(
            f"### Group {group}: Top {experiment['top_k']}"
        )
        lines.append("")

        lines.append("| Source | Retrieved Chunks | Average Ratio |")
        lines.append("|---|---:|---:|")

        for source, data in summary["source_distribution"].items():

            ratio = data["average_ratio"]

            lines.append(
                f"| {source} | {data['count']} | {ratio:.2%} |"
            )

        lines.append("")

    # =====================================
    # Per Question Results
    # =====================================

    lines.append("## 3. Per Question Results")
    lines.append("")

    for group in ["A", "B"]:

        experiment = report["experiments"][group]

        lines.append(
            f"### Group {group}: Top {experiment['top_k']}"
        )
        lines.append("")

        for item in experiment["results"]:

            metrics = item["metrics"]
            duplicate = item["duplicate_analysis"]

            lines.append(f"**Question:** {item['question']}")
            lines.append("")

            lines.append(
                f"- Target: {item['expected_article']}"
            )

            lines.append(
                f"- Hit: {metrics['hit']}"
            )

            lines.append(
                f"- First Relevant Rank: {metrics['first_relevant_rank']}"
            )

            lines.append(
                f"- MRR: {metrics['reciprocal_rank']:.3f}"
            )

            lines.append(
                f"- Precision@K: {metrics['precision_at_k']:.2%}"
            )

            lines.append(
                f"- Relevant Chunks: {metrics['relevant_count']}"
            )

            lines.append(
                f"- Retrieved Chunks: {metrics['retrieved_count']}"
            )

            lines.append(
                f"- Duplicate Count: {duplicate['duplicate_count']}"
            )

            lines.append(
                f"- Duplicate Rate: {duplicate['duplicate_rate']:.2%}"
            )

            lines.append("")
            lines.append("**Source Distribution:**")
            lines.append("")

            for source, data in item["source_distribution"].items():

                lines.append(
                    f"- {source}: {data['count']} "
                    f"({data['ratio']:.2%})"
                )

            lines.append("")
            lines.append("**Retrieved Chunks:**")
            lines.append("")

            for retrieved in item["retrieved_items"]:

                lines.append(
                    f"- Rank {retrieved['rank']}: "
                    f"{retrieved['source']} / "
                    f"{retrieved['article']}"
                )

            lines.append("")

    # =====================================
    # Conclusion
    # =====================================

    a_summary = report["experiments"]["A"]["summary"]
    b_summary = report["experiments"]["B"]["summary"]

    lines.append("## 4. Conclusion")
    lines.append("")

    lines.append(
        f"- Top 3 Hit Rate: {a_summary['hit_rate']:.2%}"
    )

    lines.append(
        f"- Top 5 Hit Rate: {b_summary['hit_rate']:.2%}"
    )

    lines.append(
        f"- Top 3 Precision@K: {a_summary['average_precision']:.2%}"
    )

    lines.append(
        f"- Top 5 Precision@K: {b_summary['average_precision']:.2%}"
    )

    if (
        a_summary["hit_rate"] == b_summary["hit_rate"]
        and a_summary["average_precision"] > b_summary["average_precision"]
    ):
        lines.append("")
        lines.append(
            "**Observation:** Top 3 achieved the same Hit Rate "
            "with higher Precision@K in this test dataset."
        )

    lines.append("")
    lines.append(
        "Note: Results are based on the current test dataset. "
        "More test cases are needed before generalizing the conclusion."
    )

    return "\n".join(lines)



# =====================================
# Main
# =====================================

def main():

    print("=" * 50)
    print("RAG Retrieval A/B Testing")
    print("=" * 50)

    # Load FAISS
    data = load_store()

    if data is None:
        raise RuntimeError("FAISS index or chunks not found")

    index, chunks = data

    print("FAISS total:", index.ntotal)
    print("Chunks total:", len(chunks))

    # Load test dataset
    test_cases = load_dataset()

    print("Test cases:", len(test_cases))

    # Cache embeddings to avoid duplicate calls
    embeddings = [
        create_embedding(case["question"])
        for case in test_cases
    ]

    all_experiments = {}

    for group, top_k in EXPERIMENTS.items():

        print(f"\n===== GROUP {group}: TOP_K={top_k} =====")

        # Use cached embeddings for both groups
        results = []

        for case, query_embedding in zip(test_cases, embeddings):

            retrieved = search(
                index=index,
                chunks=chunks,
                query_embedding=query_embedding,
                top_k=top_k
            )

            metrics = evaluate_retrieval(
                retrieved=retrieved,
                expected_source=case["expected_source"],
                expected_article=case["expected_article"]
            )

            retrieved_items = []

            for rank, item in enumerate(retrieved, start=1):

                chunk = item["chunk"]

                retrieved_items.append({
                    "rank": rank,
                    "source": chunk.get("source"),
                    "article": chunk.get("article"),
                    "distance": item.get("distance")
                })

            # 分析重複 Chunk
            duplicate_analysis = analyze_duplicates(retrieved)

            # 分析來源分布
            source_distribution = analyze_source_distribution(retrieved)

            results.append({
                "question": case["question"],
                "expected_source": case["expected_source"],
                "expected_article": case["expected_article"],
                "top_k": top_k,

                "metrics": metrics,
                "duplicate_analysis": duplicate_analysis,
                "source_distribution": source_distribution,

                "hit": metrics["hit"],
                "reciprocal_rank": metrics["reciprocal_rank"],
                "first_relevant_rank": metrics["first_relevant_rank"],
                "retrieved_count": len(retrieved_items),
                "retrieved_items": retrieved_items
            })

        all_experiments[group] = {
            "top_k": top_k,
            "summary": calculate_summary(results),
            "results": results
        }

    # Build report
    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total_cases": len(test_cases),
        "experiments": all_experiments
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    with open(JSON_REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=4)

    markdown = generate_markdown_report(report)

    with open(MARKDOWN_REPORT_PATH, "w", encoding="utf-8") as file:
        file.write(markdown)

    print("\n===== FINAL SUMMARY =====")

    for group, experiment in all_experiments.items():

        print(f"\nGroup {group}: Top {experiment['top_k']}")

        for metric, value in experiment["summary"].items():
            print(f"{metric}: {value}")

    print("\nReports generated:")
    print(JSON_REPORT_PATH)
    print(MARKDOWN_REPORT_PATH)


if __name__ == "__main__":
    main()
