FROM python:3.13-slim AS build
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir --no-deps --prefix=/install .

# The model is trained in the image that serves it, so library versions always match.
FROM python:3.13-slim AS train
WORKDIR /app
COPY --from=build /install /usr/local
COPY data ./data
RUN python -m spam_detector.data && python -m spam_detector.train

FROM python:3.13-slim
WORKDIR /app
COPY --from=build /install /usr/local
COPY --from=train /app/models ./models
RUN useradd --no-create-home app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["uvicorn", "spam_detector.api:app", "--host", "0.0.0.0", "--port", "8000"]
