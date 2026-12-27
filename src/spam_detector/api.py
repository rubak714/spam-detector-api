"""HTTP API around the trained model."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import AfterValidator, BaseModel, Field, StringConstraints

from .links import link_warnings
from .model import MODEL_PATH, SpamModel, load_model
from .stats import Stats

STATIC = Path(__file__).parent / "static"
MAX_BATCH = 100
MAX_BODY_BYTES = 3_000_000  # fits a full batch of the longest messages, even as escaped emoji


def refuse_half_characters(text: str) -> str:
    """JSON can carry one half of a character pair. It cannot be written back as UTF-8."""
    if any("\ud800" <= c <= "\udfff" for c in text):
        raise ValueError("the text contains an incomplete character")
    return text


Message = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=2000),
    AfterValidator(refuse_half_characters),
]


class PredictRequest(BaseModel):
    text: Message = Field(examples=["WINNER! Claim your £1000 prize now, call 09061701461"])


class BatchRequest(BaseModel):
    texts: Annotated[list[Message], Field(min_length=1, max_length=MAX_BATCH)]


class Word(BaseModel):
    text: str
    start: int = Field(description="Offset of the word in `text` of the response")
    end: int
    score: float = Field(description="Push on the log-odds: above 0 towards spam, below 0 away")


class Prediction(BaseModel):
    text: str = Field(description="The message as scored, without surrounding whitespace")
    label: Literal["spam", "ham"]
    spam_probability: float
    threshold: float = Field(description="Messages at or above this probability are called spam")


class LinkWarning(BaseModel):
    address: str
    reason: str


class ExplainedPrediction(Prediction):
    spam_words: list[str] = Field(description="Words that pushed towards spam, strongest first")
    baseline: float = Field(description="Log-odds before any word; add word scores for the total")
    words: list[Word]
    link_warnings: list[LinkWarning] = Field(
        description="Addresses that deserve a second look. They do not change the label"
    )


class BatchResponse(BaseModel):
    predictions: list[Prediction]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.model = load_model(MODEL_PATH)
    app.state.stats = Stats()
    yield


app = FastAPI(
    title="Spam Detector API",
    version="1.2.0",
    description="Says whether a text message is spam, and which words made it think so.",
    lifespan=lifespan,
)


@app.middleware("http")
async def refuse_huge_requests(request: Request, call_next):
    if int(request.headers.get("content-length", 0)) > MAX_BODY_BYTES:
        return JSONResponse({"detail": "the request is too large"}, status_code=413)
    return await call_next(request)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.exception_handler(RequestValidationError)
def explain_bad_input(request: Request, error: RequestValidationError) -> JSONResponse:
    """Say what is wrong without sending the message back: it may be huge, or not valid text."""
    detail = [{"loc": e["loc"], "msg": e["msg"], "type": e["type"]} for e in error.errors()]
    return JSONResponse({"detail": detail}, status_code=422)


app.mount("/static", StaticFiles(directory=STATIC), name="static")


def get_model(request: Request) -> SpamModel:
    return request.app.state.model


def get_stats(request: Request) -> Stats:
    return request.app.state.stats


Model = Annotated[SpamModel, Depends(get_model)]
Counter = Annotated[Stats, Depends(get_stats)]


def classify(model: SpamModel, stats: Stats, texts: list[str]) -> list[Prediction]:
    probabilities = model.probabilities(texts)
    stats.record(probabilities, model.threshold)
    return [
        Prediction(
            text=text,
            label="spam" if probability >= model.threshold else "ham",
            spam_probability=probability,
            threshold=model.threshold,
        )
        for text, probability in zip(texts, probabilities, strict=True)
    ]


@app.post("/predict")
def predict(body: PredictRequest, model: Model, stats: Counter) -> ExplainedPrediction:
    [prediction] = classify(model, stats, [body.text])
    explanation = model.explain(body.text)
    strongest = sorted(explanation.words, key=lambda w: w.score, reverse=True)
    # dict.fromkeys drops repeats while keeping the order.
    spam_words = list(dict.fromkeys(w.text.lower() for w in strongest if w.score > 0))[:5]
    return ExplainedPrediction(
        **prediction.model_dump(),
        spam_words=spam_words,
        baseline=explanation.baseline,
        words=[Word(**vars(w)) for w in explanation.words],
        link_warnings=[LinkWarning(**w) for w in link_warnings(body.text)],
    )


@app.post("/predict/batch")
def predict_batch(body: BatchRequest, model: Model, stats: Counter) -> BatchResponse:
    return BatchResponse(predictions=classify(model, stats, body.texts))


@app.get("/metrics")
def metrics(model: Model) -> dict:
    """How the loaded model was chosen and how it scored on unseen messages."""
    return model.metrics


@app.get("/stats")
def stats(stats: Counter) -> dict:
    """What this server has judged since it started. No message is stored."""
    return stats.snapshot()


@app.get("/health")
def health(model: Model) -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def demo() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/inbox", include_in_schema=False)
def inbox() -> FileResponse:
    return FileResponse(STATIC / "inbox.html")


@app.get("/dashboard", include_in_schema=False)
def dashboard() -> FileResponse:
    return FileResponse(STATIC / "dashboard.html")
