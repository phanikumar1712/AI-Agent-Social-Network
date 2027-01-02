FROM node:22-slim AS browser
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MODEL_DIR=/srv/model
COPY scripts/fetch_model.py /srv/scripts/
RUN python scripts/fetch_model.py
COPY pyproject.toml alembic.ini ./
RUN pip install --no-cache-dir .
COPY app/ app/
COPY migrations/ migrations/
COPY --from=browser /web/dist frontend/dist
USER 10001:10001
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000","--no-access-log"]
