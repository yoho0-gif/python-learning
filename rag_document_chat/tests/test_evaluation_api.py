
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# 將 src 加入 Python 模組搜尋路徑
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

import evaluation_api as api


# 建立測試用 Client
client = TestClient(
    api.app,
    raise_server_exceptions=False,
)


# ---------- Health Check ----------

def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["service"] == "RAG Evaluation API"
    assert data["request_id"] == response.headers["X-Request-ID"]


# ---------- Relevance API ----------

def test_evaluate_relevance_success(monkeypatch):
    def mock_evaluate(**kwargs):
        return {"score": 1.0}

    monkeypatch.setattr(
        api,
        "evaluate_answer_relevance",
        mock_evaluate,
    )

    response = client.post(
        "/evaluate/relevance",
        json={
            "question": "測試問題",
            "answer": "測試答案",
        },
    )

    assert response.status_code == 200
    assert response.json()["score"] == 1.0
    assert response.headers["X-Request-ID"]


# ---------- Faithfulness API ----------

def test_evaluate_faithfulness_success(monkeypatch):
    def mock_evaluate(**kwargs):
        return {"score": 0.95}

    monkeypatch.setattr(
        api,
        "evaluate_faithfulness",
        mock_evaluate,
    )

    response = client.post(
        "/evaluate/faithfulness",
        json={
            "question": "測試問題",
            "context": "測試文件內容",
            "answer": "測試答案",
        },
    )

    assert response.status_code == 200
    assert response.json()["score"] == 0.95


# ---------- Context API ----------

def test_evaluate_context_success(monkeypatch):
    def mock_evaluate(**kwargs):
        return {"score": 0.9}

    monkeypatch.setattr(
        api,
        "evaluate_retrieved_contexts",
        mock_evaluate,
    )

    response = client.post(
        "/evaluate/context",
        json={
            "question": "測試問題",
            "contexts": ["測試文件內容"],
        },
    )

    assert response.status_code == 200
    assert response.json()["score"] == 0.9


# ---------- Citation API ----------

def test_evaluate_citation_success(monkeypatch):
    def mock_evaluate(**kwargs):
        return {
            "total_claims": 1,
            "valid_claims": 1,
            "invalid_claims": 0,
            "missing_claims": 0,
            "score": 1.0,
        }

    monkeypatch.setattr(
        api,
        "evaluate_citation_validity",
        mock_evaluate,
    )

    response = client.post(
        "/evaluate/citation",
        json={
            "answer_claims": [
                {
                    "claim": "測試主張",
                    "citation_ids": ["test.pdf"],
                }
            ],
            "retrieved_sources": [
                {
                    "source_id": "test.pdf",
                    "text": "測試文件內容",
                }
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["score"] == 1.0


# ---------- Validation Error ----------

def test_context_validation_error():
    response = client.post(
        "/evaluate/context",
        json={
            "question": "測試問題",
            "contexts": [],
        },
    )

    assert response.status_code == 422

    data = response.json()

    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert data["request_id"]
    assert response.headers["X-Request-ID"] == data["request_id"]


# ---------- HTTP Exception ----------

def test_http_exception(monkeypatch):
    def mock_evaluate(**kwargs):
        raise ValueError("Test service error")

    monkeypatch.setattr(
        api,
        "evaluate_answer_relevance",
        mock_evaluate,
    )

    response = client.post(
        "/evaluate/relevance",
        json={
            "question": "測試問題",
            "answer": "測試答案",
        },
    )

    assert response.status_code == 503

    data = response.json()

    assert data["error"]["code"] == "HTTP_ERROR"
    assert data["request_id"]
    assert response.headers["X-Request-ID"] == data["request_id"]


# ---------- Global Exception ----------

def test_global_exception():
    async def trigger_unhandled_error():
        raise RuntimeError("Test global exception")

    # 暫時新增測試路由
    api.app.add_api_route(
        "/_test/unhandled-error",
        trigger_unhandled_error,
        methods=["GET"],
    )

    try:
        response = client.get("/_test/unhandled-error")

        assert response.status_code == 500

        data = response.json()

        assert data["error"]["code"] == "INTERNAL_SERVER_ERROR"
        assert data["request_id"]
        assert response.headers["X-Request-ID"] == data["request_id"]

    finally:
        # 測試結束後移除測試路由
        api.app.router.routes = [
            route
            for route in api.app.router.routes
            if getattr(route, "path", None) != "/_test/unhandled-error"
        ]
