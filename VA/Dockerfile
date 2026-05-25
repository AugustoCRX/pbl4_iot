FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p log/events log/serial
EXPOSE 5789
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "5789"]
