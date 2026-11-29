FROM python:3.12-slim AS backend
ENV PYTHONUNBUFFERED=1
WORKDIR /pms/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY backend/alembic ./alembic
COPY backend/alembic.ini ./
COPY spec /pms/spec
COPY scripts/compose/prestart.py ./
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM node:24-slim AS frontend-build
WORKDIR /pms/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM caddy:2-alpine AS web
COPY scripts/compose/Caddyfile /etc/caddy/Caddyfile
COPY --from=frontend-build /pms/frontend/dist /srv
