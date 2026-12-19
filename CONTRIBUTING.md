# Contributing

Thank you for helping. This page takes you from a fresh computer to a merged pull request.

## 1. Set up

Follow the [quick start](README.md#quick-start-on-windows) (macOS and Linux: [INSTALL.md](INSTALL.md)) and check that
the chat answers *"Routing number of Bagerhat branch"*.

If you are not a collaborator on the repository, press **Fork** on GitHub first and clone your fork.

## 2. Make a change

Never work directly on `main`. Start every change on its own branch:

```powershell
git switch main
git pull
git switch -c fix/locker-charges
```

Name branches `fix/...`, `feature/...`, `docs/...` or `data/...`.

| You changed | To see it |
|---|---|
| `frontend/` | Nothing to do, the page updates itself |
| `backend/` | Run `stop.bat`, then `start.bat` |
| `frontend/package.json`, or you pulled a change to it | `stop.bat`, then `npm ci` in `frontend`, then `start.bat` |
| `backend/requirements*.txt` or `backend/alembic/`, or you pulled a change to them | Run `setup.bat` again |

## 3. Check it

```powershell
$env:PYTHONUTF8 = '1'
.venv\Scripts\python.exe -m pytest tests/unit
cd frontend
npm run lint
npm run build
```

Lint prints three warnings on the current code. Please do not add new ones.

If you changed how answers are made (`backend/app/rag/` or `chat_service.py`), also:

- run `scripts\evaluate_rag.py` and put the result before and after in the pull request
- test with questions you did not use while fixing, so the change works for more than one sentence
- add a unit test with the question that went wrong

The security and integration tests need the project running. They use a separate test database, so your data is safe.
`test_injected_instruction_in_approved_document_is_inert` is known to fail with `qwen2.5:3b`.

## 4. Open a pull request

```powershell
git add -A
git commit -m "Answer locker charge questions"
git push -u origin fix/locker-charges
```

Open the link that Git prints, fill in the form and wait for the green check. Keep one topic per pull request: small
ones get reviewed faster. The maintainer reviews and merges.

## Rules that protect people

- **Never commit** `.env`, passwords, keys or any customer information. This repository is public.
- **Bank information needs an official public source.** Never estimate a rate, charge or phone number. If the source
  does not say it, leave it empty.
- **The assistant must not guess.** "I have no verified information" is better than a likely answer.
- **Do not add the bank's logo** without the bank's written permission, and keep the notice that this is not an
  official service.
- Write text that users see in both Bangla and English.
- Found a security problem? Tell the maintainer privately, not in a public issue.

## Good first tasks

| Task | Where to start |
|---|---|
| Replace data summaries with full official details (locker charges, for example) | `scripts/collect.py`, then approve in the dashboard |
| Make the small model ignore instructions hidden in approved documents | `backend/app/pipeline/injection.py`, `tests/integration/test_lifecycle.py` |
| Improve English answers on the small model | `backend/app/rag/evidence.py`, `backend/app/rag/prompts.py` |
| Add Banglish words the assistant does not understand yet | `backend/app/rag/banglish.py` |
| Fix the three lint warnings | `frontend/src/admin/`, `frontend/src/chat/ChatPage.tsx` |

Comment on an issue, or open one, before starting something large, so two people do not do the same work.

## For the maintainer

- Invite people: GitHub repository > **Settings > Collaborators > Add people**.
- Protect `main`: **Settings > Rules > Rulesets**, require a pull request and the `backend` and `frontend` checks.
