# VulnMart services. One image, one command — the shop.
# The store is a SQLite file the app reads on start,
# seeded from data/seed.json.
FROM python:3.13-slim
WORKDIR /app
COPY services/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY vulnmart/ ./vulnmart/
COPY data/ ./data/
ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "uvicorn", "vulnmart.app:app", "--host", "0.0.0.0", "--port", "8000"]
