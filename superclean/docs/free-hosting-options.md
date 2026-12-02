# Free-Tier Python Hosting Options (2026)

Research for serving superclean outputs — FastAPI prediction API and Streamlit dashboard.

## Comparison

| Platform | Free Tier | Cold Start | FastAPI | Streamlit | Deploy |
|----------|-----------|------------|---------|-----------|--------|
| **Render** | 512MB RAM / 0.1 vCPU / 750hrs/mo | 30-60s (sleep after 15min idle) | ✅ Native | ✅ Via Docker | Git push |
| **Fly.io** | ❌ No free tier | — | ✅ Docker | ✅ Docker | Docker+CLI |
| **Railway** | ❌ No free ($5 trial credit) | No sleep | ✅ Auto-detect | ✅ Nixpacks/Docker | Git push |
| **Cloudflare Workers** | 100K reqs/day | <5ms | ⚠️ Beta only | ❌ No | wrangler CLI |
| **Vercel** | 100GB / 1M invocations/mo | Moderate | ✅ Serverless | ❌ No (no long processes) | Git push |
| **PythonAnywhere** | 512MB / 100 CPU-sec/day | N/A (always-on) | ❌ No ASGI | ❌ No | Browser IDE |
| **Koyeb** | 512MB / 0.1 vCPU / 200MB disk | <200ms scale-to-zero | ✅ Docker | ✅ Docker | Git/Docker push |
| **Modal** | $30/mo free credits | <1s | ✅ Native ASGI | ⚠️ Possible | `pip install modal` |
| **Streamlit Cloud** | Unlimited public apps | Moderate | ❌ No | ✅ **Purpose-built** | Click deploy from GitHub |

## Recommendations

| Use case | Best option | Why |
|----------|-------------|-----|
| FastAPI API | **Render** | Best true free tier for Python web services |
| Streamlit dashboard | **Streamlit Community Cloud** | Purpose-built, one-click deploy, free |
| Low cold-start need | **Koyeb** | <200ms vs Render's 30-60s |
| Willing to pay $5/mo | **Railway** | No sleep, built-in Postgres/Redis, best DX |

## Details

See subagent research output in the session log for full platform-by-platform analysis.
