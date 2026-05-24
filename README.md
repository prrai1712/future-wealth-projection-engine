# Future Wealth Projection Engine

Production-ready Django API that generates personalized financial roadmaps from three inputs: **salary**, **city**, and **loan amount**.

## Quick start (local)

```bash
cd wealth_projection_engine
export PYTHONPATH=.
export DJANGO_SETTINGS_MODULE=config.settings.local
export USE_SQLITE=True

pip install -r ../requirements-dev.txt
python manage.py migrate
python manage.py runserver 8000
```

**API:** `POST http://127.0.0.1:8000/api/v1/projection/`

```json
{
  "salary": 100000,
  "city": "hyderabad",
  "loan_amount": 300000
}
```

Supported cities: `bangalore`, `hyderabad`, `pune`, `gurgaon`, `noida`

## Deploy to GitHub

```bash
git init
git add .
git commit -m "Initial commit: Future Wealth Projection Engine"
gh repo create future-wealth-projection-engine --public --source=. --remote=origin --push
```

## Deploy to Railway

### 1. Push code to GitHub (see above)

### 2. Create Railway project

1. Go to [railway.app](https://railway.app) and sign in.
2. **New Project** → **Deploy from GitHub repo** → select `future-wealth-projection-engine`.
3. Add **PostgreSQL** plugin to the project (Variables tab will set `DATABASE_URL`).

### 3. Set environment variables

| Variable | Value |
|----------|--------|
| `DJANGO_SETTINGS_MODULE` | `config.settings.production` |
| `DJANGO_SECRET_KEY` | *(generate a long random string)* |
| `DJANGO_DEBUG` | `False` |
| `USE_SQLITE` | `False` |

`DATABASE_URL` and `RAILWAY_PUBLIC_DOMAIN` are set automatically by Railway.

### 4. Generate domain

In Railway → your service → **Settings** → **Networking** → **Generate Domain**.

### 5. Test live API

```bash
curl --location 'https://YOUR-APP.up.railway.app/api/v1/projection/' \
--header 'Content-Type: application/json' \
--data '{
  "salary": 100000,
  "city": "hyderabad",
  "loan_amount": 300000
}'
```

Health check: `GET https://YOUR-APP.up.railway.app/health/`

### CLI deploy (optional)

```bash
railway login
railway init
railway add --database postgres
railway variables set DJANGO_SETTINGS_MODULE=config.settings.production
railway variables set DJANGO_DEBUG=False
railway variables set USE_SQLITE=False
railway variables set DJANGO_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
railway up
```

## Project structure

```
wealth_projection_engine/   # Django project root
  manage.py
  config/
  apps/wealth_projection/
requirements.txt              # Production deps (Railway)
Procfile
railway.toml
```

## License

MIT
