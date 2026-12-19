# Windows e project chalano (8 GB RAM laptop)

Docker, WSL ba GPU lagbe na. Shob data `.local/` folder e thake (git e jay na).

## Prothom bar (ekbar-i)

1. Python 3.12, Node.js 22+, PostgreSQL 15+ ar Ollama install korun (link: [README](README.md#quick-start-on-windows)).
2. `setup.bat` e double-click korun. `.env`, database, AI model ar bank er tottho shob nije toiri hobe.
3. Majhe thamle message onujayi thik kore abar `setup.bat` chalan. Ja hoye gese ta abar korbe na.

## Protidin

- **Chalu:** `start.bat` e double-click. Browser e chat khulbe: http://localhost:5173/
- **Dashboard:** http://localhost:5173/admin (username ar password `.env` file er sheshe: `SBL_ADMIN_USERNAME`, `SBL_ADMIN_PASSWORD`)
- **Bondho:** `stop.bat` e double-click. Laptop restart dile abar `start.bat` chalaben.
- Backend code bodlale `stop.bat`, tarpor `start.bat`. Frontend code nije nijei update hoy.
- Somossa hole log: `.local/logs/`

## Ki ki ase

| Ongsho | Kothay | Port |
|---|---|---|
| PostgreSQL (project er nijer data folder) | `.local/pgdata` | 5433 |
| Redis-lite (`scripts/windows/redis_lite.py`, memory te thake) | - | 6379 |
| Qdrant | `.local/qdrant` | 6333 |
| Ollama: `qwen2.5:3b` (uttor), `bge-m3` (search) | C drive er `.ollama` | 11434 |
| Backend / Frontend | `backend` / `frontend` | 8000 / 5173 |

## Choto laptop er jonno `.env` setting

| Setting | Kaj |
|---|---|
| `DIRECTORY_DIRECT_ANSWERS=true` | Branch ar ATM er uttor AI chhara shorashori database theke ashe |
| `EXTRACTIVE_LANGUAGES=bn` | Bangla prosne AI na likhe verified source er lekha dekhay. Choto model Bangla bhul lekhe |
| `LLM_MODEL=qwen2.5:3b` | Boro PC te `qwen3:8b` diye upor er duita setting `false` ar khali kore din |
| `RERANKER_ENABLED=false` | Pray 2 GB RAM bachay |

## Data

- `scripts/load_structured_data.py --approve admin`: repo r `data/structured` load kore (`setup.bat` eta nijei kore).
- `scripts/collect.py --max-pages 45`: official website theke notun lekha ane; dashboard e approve korle chatbot use korbe.

Script chalanor age PowerShell e: `$env:PYTHONUTF8 = '1'`, tarpor `.venv\Scripts\python.exe scripts\...`

## Test

```powershell
$env:PYTHONUTF8 = '1'; .venv\Scripts\python.exe -m pytest tests/unit tests/security tests/integration
```
