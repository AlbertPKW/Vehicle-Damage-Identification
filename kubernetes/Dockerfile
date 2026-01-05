FROM python:3.13-slim-bookworm

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH"

COPY kubernetes/pyproject.toml ./pyproject.toml
COPY kubernetes/uv.lock ./uv.lock
#COPY kubernetes/.python-version ./

RUN uv sync --locked

COPY kubernetes/app.py ./app.py
COPY vehicle_classifier_mobilenet_v2.onnx .
COPY vehicle_classifier_mobilenet_v2.onnx.data .

EXPOSE 8080
ENTRYPOINT ["uv", "run", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
