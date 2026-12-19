# Sonali Finance Assistant

**Ask about Sonali Bank's accounts, loans, cards, branches and ATMs in Bangla, English or Banglish, and see the source of every answer.**

[![CI](https://github.com/Naorin-islam/sonalifinanceasist/actions/workflows/ci.yml/badge.svg)](https://github.com/Naorin-islam/sonalifinanceasist/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776ab)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688)
![React 19](https://img.shields.io/badge/React-19-149eca)
![Qdrant](https://img.shields.io/badge/Qdrant-vector%20search-dc244c)
![Ollama](https://img.shields.io/badge/Ollama-local%20AI-333333)

![Home page of Sonali Finance Assistant](docs/images/home.png)

The assistant answers only from public bank information that an administrator has approved. If the approved
information does not cover a question, it says so instead of guessing. By default the AI models run on your own
computer, so questions are not sent to an outside AI service.

> **An internship project, not an official Sonali Bank PLC service.** Always confirm rates, charges and rules with
> the bank.

[Quick start](#quick-start-on-windows) · [How it works](#how-it-works) · [Contributing](#contributing) · [Tests and results](#tests-and-results) · [Known limitations](#known-limitations) · [Documents](#documents)

## What it does

**For customers**

- Understands Bangla, English and Banglish (*"personal loan er jonno ki ki kagoj lagbe"*)
- Links each answer to the page it came from
- Finds branches and ATMs: routing number, address and phone, straight from the database
- Never asks for a PIN, OTP, password or card number

**For administrators** (`/admin`)

- Review each document next to its original, then approve or reject it
- Upload PDFs, collect pages from the official website, rebuild the search index
- Three roles, user feedback, data-quality reports and a log of every action

## Quick start on Windows

Works on a laptop with **8 GB RAM and no graphics card**. Docker is not needed.

**1. Install these programs**

| Program | Version |
|---|---|
| [Git](https://git-scm.com/download/win) | any recent |
| [Python](https://www.python.org/downloads/release/python-31210/) | 3.12 exactly |
| [Node.js](https://nodejs.org/) | 22 or newer |
| [PostgreSQL](https://www.postgresql.org/download/windows/) | 15 or newer |
| [Ollama](https://ollama.com/download) | any recent |

Keep about 6 GB of disk space free. The AI models take about 3 GB of it.

**2. Download and set up the project**

```powershell
git clone https://github.com/Naorin-islam/sonalifinanceasist.git
cd sonalifinanceasist
.\setup.bat
```

`setup.bat` creates the settings file with new random passwords, installs the packages, creates a separate database
inside the project folder, downloads the AI models and loads the bundled bank information. If it stops, fix what the
message says and run it again: finished steps are skipped.

**3. Start it**

```powershell
.\start.bat
```

| Address | What |
|---|---|
| http://localhost:5173 | Home page and chat |
| http://localhost:5173/admin | Dashboard. The login is at the end of your `.env` file |
| http://localhost:8000/api/v1/docs | API documentation |

Stop everything with `stop.bat`. Daily use in Banglish: [WINDOWS.md](WINDOWS.md).

**macOS, Linux or Docker:** follow [INSTALL.md](INSTALL.md).

## How it works

```mermaid
flowchart LR
    Q([Question]) --> G[Safety check and<br/>question type]
    G -->|branch or ATM| DB[(PostgreSQL)]
    G -->|everything else| S[Search approved text<br/>Qdrant and bge-m3]
    S --> C{Is the answer<br/>covered?}
    C -->|no| N[Says it has no<br/>verified information]
    C -->|yes, Bangla| B[Quotes the source]
    C -->|yes, English| E[Local AI writes the answer,<br/>numbers are checked]
    DB --> A([Answer with source])
    B --> A
    E --> A
```

This is the laptop setup that `setup.bat` creates. Bangla answers are quoted because the small AI model makes
mistakes when it writes Bangla. On a stronger computer, set `LLM_MODEL=qwen3:8b` and clear `EXTRACTIVE_LANGUAGES` in
`.env`, and the AI writes both languages.

**Using an Ollama server instead of your own computer.** Set these in `.env`, then run `stop.bat` and `start.bat`:

```ini
OLLAMA_BASE_URL=https://your-server.example
OLLAMA_API_KEY=your-key
# only while the server does not have the bge-m3 search model:
EMBEDDING_BASE_URL=http://127.0.0.1:11434
```

Questions are then sent to that server. Use an `https://` address: with `http://`, the key and the questions travel
unencrypted.

**Where things are**

| Folder | Contents |
|---|---|
| [`backend/app/rag/`](backend/app/rag) | How a question becomes an answer: question type, search, evidence check, prompts |
| [`backend/app/`](backend/app) | API, sign-in, database models, document processing (Python, FastAPI) |
| [`frontend/src/`](frontend/src) | `home/` home page, `chat/` chat window, `admin/` dashboard (React, TypeScript) |
| [`data/structured/`](data/structured) | The approved bank information as JSON |
| [`scripts/`](scripts) | Setup, data collection, evaluation, backup |
| [`tests/`](tests) | Unit, security and integration tests, and the evaluation questions |
| [`docs/`](docs) | Design documents |

## Contributing

Help is welcome, from fixing a typo to improving answers. [CONTRIBUTING.md](CONTRIBUTING.md) explains the whole way
from a first branch to a merged pull request, and lists good first tasks.

In short: create a branch, make one change, run the checks below, open a pull request. GitHub runs the unit tests,
lint and build on every pull request.

Found a wrong answer? [Open an issue](https://github.com/Naorin-islam/sonalifinanceasist/issues/new/choose) with the
exact question and a link to the correct page.

## Tests and results

```powershell
$env:PYTHONUTF8 = '1'
.venv\Scripts\python.exe -m pytest tests/unit                                        # fast, needs nothing running
.venv\Scripts\python.exe -m pytest tests/unit tests/security tests/integration       # needs the project running
.venv\Scripts\python.exe scripts\evaluate_rag.py                                     # 104 questions, slow without a GPU
```

Measured on 104 questions, of which 80 can be answered from public bank information:

| | Laptop setup (`qwen2.5:3b`) | Larger setup (`qwen3:8b` with reranker) |
|---|---|---|
| Fully correct, all | 49 of 80 (61%) | 62 of 80 (78%) |
| Fully correct, Bangla | 29 of 40 | 28 of 40 |
| Fully correct, English | 20 of 40 | 34 of 40 |
| Correctly said "no verified information" | 14 of 14 | 11 of 14 |
| Typical time for an answer, Bangla / English | 0.2 s / 17 s | 36 s / 18 s |

The two setups ran on different computers and with different versions of the code and data, so compare them only
roughly. Full results: [laptop](data/reports/evaluation/qwen2.5-3b/rag_evaluation.json),
[larger](data/reports/evaluation/rag_evaluation.json).

## Known limitations

- **Some details are missing.** Parts of the bundled data are summaries, so questions such as locker charges may get
  "no verified information".
- **English answers are weaker on the small model**, as the table shows.
- **One security test fails with `qwen2.5:3b`:** if an approved document contains a hidden instruction, the small
  model can follow it. Read documents carefully before approving them.
- **Not ready for real customers.** A public launch needs the bank's permission, checked data and a security review.

## Documents

| | |
|---|---|
| Understand the system | [System architecture](docs/SYSTEM_ARCHITECTURE.md) · [How answers are made](docs/RAG_ARCHITECTURE.md) · [Database](docs/DATABASE_DESIGN.md) · [API](docs/API_DOCUMENTATION.md) |
| Run it | [User guide](docs/USER_GUIDE.md) · [Installation](INSTALL.md) · [Deployment](docs/DEPLOYMENT_GUIDE.md) |
| Data, quality and safety | [Data collection](docs/DATA_COLLECTION_STRATEGY.md) · [Testing](docs/TESTING_STRATEGY.md) · [Security](docs/SECURITY_ARCHITECTURE.md) |
| Plan and history | [Product requirements](docs/PRD.md) · [Specification](docs/SRS.md) · [Implementation log](docs/IMPLEMENTATION_LOG.md) |

## Maintainer

**Naorin Islam Rupon**, Intern · [@Naorin-islam](https://github.com/Naorin-islam)
