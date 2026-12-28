FROM python:3.13.2
WORKDIR /app

COPY . .

COPY . .
RUN pip install --no-cache-dir -r requirements.lock

CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8080"]

