# Recovering a ScoutMonitor AI workstation

This is a non-destructive recovery checklist for a missing VS Code folder, local `.env`, or uncertain PostgreSQL setup. Source code can be recovered from GitHub; **private configuration values and local database records cannot be recovered from GitHub** unless separately backed up.

Do not share API tokens, passwords, private database URLs, or the complete `.env` in issues, screenshots, chat, logs, or commits.

## 1. Find the existing project first (Windows PowerShell)

Open VS Code **File → Open Recent** and search File Explorer for `ScoutMonitor-AI`. An unavailable VS Code workspace is not proof that the folder was deleted.

These commands **only list paths or Windows service status**:

```powershell
Get-ChildItem -Path $HOME -Directory -Filter "ScoutMonitor-AI" -Recurse -ErrorAction SilentlyContinue | Select-Object FullName
Get-ChildItem -Path $HOME -File -Filter ".env" -Recurse -Force -ErrorAction SilentlyContinue | Select-Object FullName
Get-Service -Name "*postgres*" -ErrorAction SilentlyContinue | Select-Object Name, Status
```

Other projects may also have a `.env` file. Check its location before opening it. Look in Windows Recycle Bin, OneDrive Recycle Bin if you used OneDrive, File History/Previous Versions, and your password manager. **Do not post the file contents.**

If an earlier project or database still exists, back it up separately **before** creating databases, restoring anything, applying migrations, or cleaning Docker volumes.

## 2. Restore committed source into a *new* folder

If you cannot locate your original folder, choose an unused directory name rather than overwriting anything:

```powershell
cd $HOME
git clone https://github.com/FerhatU9/ScoutMonitor-AI.git ScoutMonitor-AI-Recovered
cd ScoutMonitor-AI-Recovered
git status
```

Git refuses to clone over a non-empty existing directory. Open this folder in VS Code using **File → Open Folder**. The `main` branch contains the application and synthetic demonstration data.

The separate Docker development environment is in [draft pull request #11](https://github.com/FerhatU9/ScoutMonitor-AI/pull/11). It is **not part of `main` yet**; do not assume Docker files are missing from your clone by mistake.

## 3. Rebuild local configuration without inventing secrets

Check whether the old `.env` is actually missing. Only if it is missing, create a local copy of the public template:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
py scripts\check_local_config.py
```

The checker reads your local `.env` **without printing any values**, connecting to services, or changing files. It reports names and statuses (`missing`, `placeholder`, `present`) only. It cannot verify that a present credential works.

The repository uses these fields:

| Setting | Recovery |
|---|---|
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Identify the **existing** PostgreSQL server and database first; recover or carefully reset credentials only if necessary |
| `GOOGLE_API_KEY` | Retrieve an existing key from its provider account if permitted, or issue a replacement and revoke the lost key if appropriate |
| `GEMINI_MODEL` | Use a currently supported model available to your account, rather than assuming the template value works |
| `SPORTMONKS_API_TOKEN` | Optional: use your provider account to obtain or replace a token when ingestion is needed; verify licensing |
| `OIDC_ISSUER`, `OIDC_AUDIENCE`, `OIDC_JWKS_URL` | The template contains illustrative values; real organization login requires a configured trusted identity provider |
| `SCOUTMONITOR_DOCKER_DB_PASSWORD` | Required **only** for the separate Docker environment in PR #11; generate a new, distinct local secret |
| `SCOUTMONITOR_DATABASE_URL`, `SCOUTMONITOR_PRIVATE_DATABASE_URL` | Optional deployment/organization settings; never copy unknown URLs or paste their credentials into chat |

The `.env` file is Git-ignored. Check `git status` before any push, and never force-add it. A recreated template is not proof of recovered credentials.

## 4. Protect existing PostgreSQL records

The old local Streamlit reporting workflow may contain player observations, alerts, and reviewed AI reports in a pre-existing database, often named `scoutmonitor_db`. The modern demo environment uses `scoutmonitor_demo`. **These are not interchangeable.**

Open pgAdmin or inspect your local PostgreSQL service, and verify database names before continuing. If you locate the old database, use pgAdmin's **Backup** function and store the backup outside the repository. Confirm backup integrity before making any migration decisions.

Do **not** run any of the following against an existing unknown database:

- `alembic stamp` or `alembic upgrade` without reviewing the target and its history
- `docs/schema.sql`, `docs/demo_seed.sql`, or any reset/restore script
- `dropdb`, `docker compose down -v`, or volume pruning

The included Alembic migrations are guarded for **new empty databases** and should not be used to adopt the legacy report database. See [database safety](database.md).

If you cannot locate the old database, we can create **a new isolated demo database** later, but do not describe the old player reports as recovered.

## 5. Verify the source without credentials

The synthetic FastAPI endpoints can run locally without Gemini, Sportmonks, or PostgreSQL:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` while the API command is running. The demonstration validation endpoint should report 20 fictional players (two records with missing metrics). This does **not** validate the private report database or hosted sign-in.

Stop Uvicorn with **Ctrl+C**. Restore real credentials only to the local untracked `.env` after checking the original services and backing up any existing reports.

## 6. Recovery acceptance checklist

- [ ] Existing folders and possible `.env` backups checked; no credentials shared
- [ ] Fresh Git checkout opens in VS Code
- [ ] Local configuration reviewed without exposing values
- [ ] Existing PostgreSQL database status identified and backed up when present
- [ ] Credential-free API checks work and automated tests run
- [ ] Missing credentials are recreated only through their real providers
- [ ] Docker PR #11 is evaluated separately before deployment or merging

**Boundary:** Recovering a local workspace does not make ScoutMonitor AI commercially deployable. Customer identities, organization-private reports, licensed football data, end-to-end testing, and operational controls remain outstanding.
