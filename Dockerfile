FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY database ./database
COPY run.py .

RUN mkdir -p database

EXPOSE 8011

ENV PORT=8011
ENV APP_HOST=0.0.0.0
ENV DB_DATABASE=/app/database/database.sqlite

CMD ["gunicorn", "-b", "0.0.0.0:8011", "run:app"]
