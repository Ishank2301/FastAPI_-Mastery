FROM python:3.12-slim AS wheels
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --wheel-dir /wheels -r requirements.txt "uvicorn>=0.34,<1"

FROM python:3.12-slim AS server
RUN useradd --create-home practice
WORKDIR /app
RUN --mount=type=bind,from=wheels,source=/wheels,target=/wheels pip install --no-index --no-cache-dir /wheels/*.whl
COPY main.py index.html ./
ENV PYTHONDONTWRITEBYTECODE=1
USER practice
EXPOSE 8000
HEALTHCHECK --interval=4s --timeout=3s --retries=15 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health')"
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
