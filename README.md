# SuperSet loyihasi

Docker + PostgreSQL + Apache Superset + avtomatik prediction.

## Tuzilma
- `docker-compose.yml` — Superset, Postgres, Redis
- `docker/` — Superset ishga tushirish skriptlari
- `dashboards/` — "Statistika" dashboard eksportlari (YAML + Parquet)
- `.env.example` — muhit o'zgaruvchilari namunasi (`cp .env.example docker/.env`)

## Ishga tushirish
```bash
git clone <repo-url> && cd <repo>
cp .env.example docker/.env
docker compose up -d
# Superset: http://localhost:8088
```
