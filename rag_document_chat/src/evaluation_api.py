import time
import uuid


from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from logging_config import logger
from pydantic import BaseModel, Field

from evaluation.answer_relevance import (
    evaluate_answer_relevance,
)
from evaluation.faithfulness import (
    evaluate_faithfulness,
)
from evaluation.context_relevance import (
    evaluate_retrieved_contexts,
)
from evaluation.citation_evaluation import (
    evaluate_citation_validity,
)


app = FastAPI(
    title="RAG Evaluation API",
    description="Evaluate relevance, faithfulness and citations.",
    version="1.0.0",
)

# ---------- Global Exception Handlers ----------

def get_request_id(request: Request):
    return getattr(
        request.state,
        "request_id",
        "unknown",
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
):
    request_id = get_request_id(request)

    logger.warning(
        f"HTTP EXCEPTION | "
        f"request_id={request_id} | "
        f"status_code={exc.status_code} | "
        f"detail={exc.detail}"
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": "HTTP_ERROR",
                "message": str(exc.detail),
            },
            "request_id": request_id,
        },
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    request_id = get_request_id(request)

    logger.warning(
        f"VALIDATION ERROR | "
        f"request_id={request_id} | "
        f"errors={exc.errors()}"
    )

    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request data validation failed.",
                "details": [
                    {
                        "location": error["loc"],
                        "message": error["msg"],
                        "type": error["type"],
                    }
                    for error in exc.errors()
                ],
            },
            "request_id": request_id,
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception,
):
    request_id = get_request_id(request)

    logger.exception(
        f"UNHANDLED EXCEPTION | "
        f"request_id={request_id} | "
        f"error_type={type(exc).__name__}"
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected server error occurred.",
            },
            "request_id": request_id,
        },
        headers={
            "X-Request-ID": request_id,
        },
    )

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    # 產生唯一 Request ID
    request_id = str(uuid.uuid4())

    # 記錄開始時間
    start_time = time.perf_counter()

    # 將 Request ID 存入 request.state
    request.state.request_id = request_id

    logger.info(
        f"REQUEST START | "
        f"request_id={request_id} | "
        f"method={request.method} | "
        f"path={request.url.path}"
    )

    try:
        response = await call_next(request)

        # 計算執行時間
        process_time = time.perf_counter() - start_time

        response.headers["X-Request-ID"] = request_id

        logger.info(
            f"REQUEST END | "
            f"request_id={request_id} | "
            f"status_code={response.status_code} | "
            f"process_time={process_time:.4f}s"
        )

        return response

    except Exception:
        process_time = time.perf_counter() - start_time

        logger.exception(
            f"REQUEST FAILED | "
            f"request_id={request_id} | "
            f"process_time={process_time:.4f}s"
        )

        raise



# ---------- Request Models ----------

class RelevanceRequest(BaseModel):
    question: str
    answer: str


class FaithfulnessRequest(BaseModel):
    question: str
    context: str
    answer: str


class ContextRequest(BaseModel):
    question: str
    contexts: list[str] = Field(min_length=1)


class Source(BaseModel):
    source_id: str
    text: str


class AnswerClaim(BaseModel):
    claim: str
    citation_ids: list[str] = Field(default_factory=list)


class CitationRequest(BaseModel):
    answer_claims: list[AnswerClaim]
    retrieved_sources: list[Source]


# ---------- Health Check ----------

@app.get("/health")
def health_check(request: Request):
    request_id = request.state.request_id

    logger.info(
        f"HEALTH CHECK SUCCESS | "
        f"request_id={request_id}"
    )

    return {
        "status": "ok",
        "service": "RAG Evaluation API",
        "request_id": request_id,
    }

# ---------- Answer Relevance ----------

@app.post("/evaluate/relevance")
def evaluate_relevance(
    request: RelevanceRequest,
    http_request: Request,
):
    request_id = http_request.state.request_id
    start_time = time.perf_counter()

    try:
        result = evaluate_answer_relevance(
            question=request.question,
            answer=request.answer,
        )

        elapsed_time = time.perf_counter() - start_time

        logger.info(
            f"ENDPOINT SUCCESS | "
            f"endpoint=/evaluate/relevance | "
            f"request_id={request_id} | "
            f"elapsed_time={elapsed_time:.4f}s"
        )

        return result

    except Exception:
        elapsed_time = time.perf_counter() - start_time

        logger.exception(
            f"ENDPOINT FAILED | "
            f"endpoint=/evaluate/relevance | "
            f"request_id={request_id} | "
            f"elapsed_time={elapsed_time:.4f}s"
        )

        raise HTTPException(
            status_code=503,
            detail="Relevance evaluation service unavailable.",
        )


# ---------- Faithfulness ----------

@app.post("/evaluate/faithfulness")
def evaluate_faithfulness_api(
    request: FaithfulnessRequest,
    http_request: Request,
):
    request_id = http_request.state.request_id
    start_time = time.perf_counter()

    try:
        result = evaluate_faithfulness(
            question=request.question,
            context=request.context,
            answer=request.answer,
        )

        elapsed_time = time.perf_counter() - start_time

        logger.info(
            f"ENDPOINT SUCCESS | "
            f"endpoint=/evaluate/faithfulness | "
            f"request_id={request_id} | "
            f"elapsed_time={elapsed_time:.4f}s"
        )

        return result

    except Exception:
        elapsed_time = time.perf_counter() - start_time

        logger.exception(
            f"ENDPOINT FAILED | "
            f"endpoint=/evaluate/faithfulness | "
            f"request_id={request_id} | "
            f"elapsed_time={elapsed_time:.4f}s"
        )

        raise HTTPException(
            status_code=503,
            detail="Faithfulness evaluation service unavailable.",
        )

# ---------- Context Relevance ----------

@app.post("/evaluate/context")
def evaluate_context_api(
    request: ContextRequest,
    http_request: Request,
):
    request_id = http_request.state.request_id
    start_time = time.perf_counter()

    try:
        result = evaluate_retrieved_contexts(
            question=request.question,
            contexts=request.contexts,
        )

        elapsed_time = time.perf_counter() - start_time

        logger.info(
            f"ENDPOINT SUCCESS | "
            f"endpoint=/evaluate/context | "
            f"request_id={request_id} | "
            f"elapsed_time={elapsed_time:.4f}s"
        )

        return result

    except Exception:
        elapsed_time = time.perf_counter() - start_time

        logger.exception(
            f"ENDPOINT FAILED | "
            f"endpoint=/evaluate/context | "
            f"request_id={request_id} | "
            f"elapsed_time={elapsed_time:.4f}s"
        )

        raise HTTPException(
            status_code=503,
            detail="Context evaluation service unavailable.",
        )


# ---------- Citation Validity ----------

@app.post("/evaluate/citation")
def evaluate_citation_api(
    request: CitationRequest,
    http_request: Request,
):
    request_id = http_request.state.request_id
    start_time = time.perf_counter()

    try:
        answer_claims = [
            item.model_dump()
            for item in request.answer_claims
        ]

        retrieved_sources = [
            item.model_dump()
            for item in request.retrieved_sources
        ]

        result = evaluate_citation_validity(
            answer_claims=answer_claims,
            retrieved_sources=retrieved_sources,
        )

        elapsed_time = time.perf_counter() - start_time

        logger.info(
            f"ENDPOINT SUCCESS | "
            f"endpoint=/evaluate/citation | "
            f"request_id={request_id} | "
            f"elapsed_time={elapsed_time:.4f}s"
        )

        return result

    except Exception:
        elapsed_time = time.perf_counter() - start_time

        logger.exception(
            f"ENDPOINT FAILED | "
            f"endpoint=/evaluate/citation | "
            f"request_id={request_id} | "
            f"elapsed_time={elapsed_time:.4f}s"
        )

        raise HTTPException(
            status_code=503,
            detail="Citation evaluation service unavailable.",
        )
