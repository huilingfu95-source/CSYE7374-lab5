"""FastAPI application for the LLM inference service."""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .metrics import get_metrics, record_latency, record_request
from .model import load_model
from .service import generate_response

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the model once when the process starts."""
    load_model()
    yield


app = FastAPI(title="LLMOps Assignment 3", lifespan=lifespan)


class PredictionRequest(BaseModel):
    """Request body for model inference."""

    text: str = Field(min_length=1)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(request: PredictionRequest):
    record_request()
    started = time.perf_counter()
    try:
        return generate_response(request.text)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("inference failed")
        raise HTTPException(status_code=500, detail="inference failed") from exc
    finally:
        record_latency(time.perf_counter() - started)


@app.get("/metrics")
def metrics():
    return get_metrics()
