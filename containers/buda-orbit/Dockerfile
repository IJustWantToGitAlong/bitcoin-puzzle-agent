# BUDA supplies worker.py and task.json in /app; do not COPY files here.
FROM python:3.12-slim
WORKDIR /app
CMD ["python", "worker.py", "--input", "task.json", "--output", "result.json"]
