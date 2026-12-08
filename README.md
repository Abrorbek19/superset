# SuperSet: sotuv prognozi

Oylik sotuv daromadini bashorat qiladigan loyiha. Prediction avtomatik ishlaydi, natija PostgreSQL'ga yoziladi va Apache Superset dashboard'ida ko'rsatiladi. Hammasi Docker orqali ishga tushadi.

## Loyiha qanday ishlaydi

```
GitHub (kod) ──► Docker (predictor) ──► PostgreSQL ──► Superset (dashboard)
                    │                  sales_forecast
                    └─ har soatda qayta bashorat qiladi
```

1. **Ma'lumot:** `data/US_Regional_Sales_Data.csv`, AQShdagi do'kon sotuvlari (taxminan 8000 buyurtma).
2. **Model:** buyurtmalar oylar bo'yicha jamlanadi (32 oy), `LinearRegression` modeli oylik daromadning o'sish yo'nalishini o'rganadi (`predictor/train.py`).
3. **Prediction:** `predictor/predict.py` o'tgan oylar uchun model hisobini va kelasi 6 oy uchun bashoratni Postgres'dagi `sales_forecast` jadvaliga yozadi. U har soatda o'zi qayta ishlaydi.
4. **Dashboard:** Superset shu jadvaldan "Sotuv prognozi" grafigini chizadi.

## Tuzilma

| Papka / fayl | Vazifasi |
|---|---|
| `predictor/` | Model o'rgatish (`train.py`), prediction (`predict.py`), `Dockerfile` |
| `data/` | Sotuvlar ma'lumoti (CSV) |
| `docker-compose.yml` | Servislar: Superset, Postgres, Redis, predictor, worker |
| `docker/` | Superset ishga tushirish skriptlari va sozlamalari |
| `dashboards/` | "Statistika" dashboard eksporti (YAML va Parquet) |
| `scripts/export_dashboard.sh` | Dashboard'ni eksport qilib GitHub'ga yuboradi |
| `.env.example` | Muhit o'zgaruvchilari namunasi |

`docker-compose.yml` dagi `predictor` servisi kodni to'g'ridan-to'g'ri GitHub'dan yig'adi (`context: https://github.com/Abrorbek19/superset.git#main`).

## Ishga tushirish

```bash
git clone https://github.com/Abrorbek19/superset.git
cd superset
cp .env.example docker/.env
docker compose up -d
```

Birinchi ishga tushish bir necha daqiqa oladi. Keyin:

- Superset: http://localhost:8088 (login `admin`, parol `admin`)
- Holatni ko'rish: `docker ps`

## Prediction natijasini tekshirish

```bash
docker logs superset_predictor
docker exec superset_db psql -U examples -d examples \
  -c "select month, actual_revenue, predicted_revenue, is_forecast from sales_forecast order by month desc limit 8;"
```

Jadval ustunlari:

| Ustun | Ma'nosi |
|---|---|
| `month` | Oy |
| `actual_revenue` | Haqiqiy daromad (bashorat oylarida bo'sh) |
| `predicted_revenue` | Modelning hisobi / bashorati |
| `is_forecast` | `true`, agar oy kelajak uchun bashorat bo'lsa |
| `predicted_at` | Bashorat qilingan vaqt |

## Superset'da datasetni ulash

1. **Datasets → + Dataset**
2. Database: `examples`, Schema: `public`, Table: `sales_forecast`
3. Shu dataset asosida **Line Chart** yasalgan: X-axis `month`, metrikalar `SUM(actual_revenue)` va `SUM(predicted_revenue)`.

Tayyor dashboard'ni boshqa Superset'ga yuklash uchun: **Dashboards → Import** va `dashboards/statistika_yaml.zip` ni tanlang.

## Dashboard'ni yangilash

Dashboard'da o'zgarish qilgach, bitta buyruq eksportni olib GitHub'ga yuboradi:

```bash
bash scripts/export_dashboard.sh
```

## To'xtatish

```bash
docker compose down
```