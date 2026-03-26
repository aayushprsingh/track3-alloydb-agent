FROM python:3.11-slim

WORKDIR /app

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ .
COPY sql/ ./sql/

ENV PORT=8080

CMD ["python", "app.py"]
