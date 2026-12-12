# LLMOps Assignment 3: Deploying and Operating an LLM Service

This assignment builds on PromptOps and ModelOps by turning a lightweight Hugging Face model into a small, testable inference service.

## Objective

You will practice the operational lifecycle:

```text
Model -> Inference Application -> API -> Testing -> Container -> Health/Metrics
```

The goal is an understandable local service, not a production-scale platform. The instructor-selected model is configured as `sshleifer/tiny-gpt2` in `src/config.py`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

## Test-Driven Workflow

The starter repository contains real tests and incomplete functions marked `# TODO: STUDENT IMPLEMENT`. Run the tests first; they should fail meaningfully before the TODOs are completed.

```bash
make test
```

For each failure, find the related TODO, ask GitHub Copilot for help, implement and review the change, and run the tests again. Model tests use fakes so ordinary unit tests do not download or execute the Hugging Face model.

## Commands

```bash
make install
make test
make lint
make check
make run
make build
```

Run `make check` and `make build` before submitting. The Docker image can be started with:

```bash
docker run -p 8000:8000 llmops-assignment-3
```

## Local API Checks

With `make run` running in another terminal:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"The database connection is failing."}'
curl http://localhost:8000/metrics
```

## Assignment Tasks

Complete the TODOs in configuration, model loading and inference, service validation, FastAPI endpoints, request handling, and metrics. Load the model once at application lifetime rather than once per request. Keep model logic in `src/model.py`, application behavior in `src/service.py`, and HTTP concerns in `src/api.py`.

## Operational Analysis

1. Why should the model be loaded once rather than for every request?

   Loading tokenizer and weights is slow and uses a lot of memory. Doing it on every request adds latency, can run the process out of memory when requests overlap, and repeats the same work. This service loads the model in the FastAPI lifespan, keeps it in module globals, and reuses that one copy for every prediction.

2. Why is a health endpoint useful?

   `/health` is a cheap check that the process is up and accepting HTTP traffic. Load balancers, Docker, and Kubernetes can use it for restarts and readiness without paying for a model call. It also gives a person a quick way to tell "the server is down" apart from "inference failed."

3. What should happen when inference fails?

   The process should stay up. Invalid input is rejected with HTTP 422 before the model runs. If generation itself fails, the API logs the traceback and returns HTTP 500 with a stable error body, and the request is still counted in the metrics. One bad request should not take down the service.

4. Why should application logic be separated from the API layer?

   `src/api.py` should only parse HTTP and choose status codes. Validation and the response shape live in `src/service.py`, and Hugging Face calls live in `src/model.py`. That split lets the service be unit tested with fakes, reused by something other than FastAPI, and changed without rewriting the routes.

5. What metrics would you monitor in a real production LLM service?

   Request rate, error rate, and latency percentiles (p50, p95, p99), plus time to first token, input and output token counts, queue depth, model load time, and CPU, memory, or GPU saturation. Those show whether the service is slow, failing, or out of capacity, and they are the basis for cost and autoscaling.

6. What limitations does this simple service have?

   It is one process with in-memory metrics that disappear on restart. There is no authentication, rate limit, request queue, or batching. The model is a tiny GPT-2, so the text is not a useful answer. Logs are local, there is no model version or rollback, and several workers would each load their own copy and keep separate metrics.

## Copilot Policy

GitHub Copilot may help with FastAPI, Pydantic, mocking, error handling, Docker, debugging, and Ruff. You remain responsible for understanding, reviewing, and testing the generated code.
