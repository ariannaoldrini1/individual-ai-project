# Setup log

This file records project setup actions and their verification.

## 2026-11-12

- Initialized the requested project folders and Markdown files in `C:\Users\arian\Documents\creative-judges`.
- Recorded the preliminary research question and initial project rules.
- No software installed, data downloaded, or analyses run.

## Python setup attempt — 2026-11-12

- Project root: `C:\Users\arian\Documents\creative-judges`; no nested project folder was created.
- Command: `uv init --python 3.12`.
  - The initial sandboxed attempt failed to initialize `C:\Users\arian\AppData\Local\uv\cache` with Windows error 183.
  - The approved retry succeeded: `Initialized project creative-judges`.
  - uv warned that Git was not on PATH and it could not obtain an author name.
- Command: `uv add pandas statsmodels matplotlib numpy scipy pyarrow`.
  - The sandboxed attempt failed with the same cache initialization error.
  - Permission to retry outside the sandbox was rejected; installation did not proceed.
- Python version: requested 3.12; the installed interpreter version has not been verified.
- Installed package versions: not available; package installation has not completed.
- File checks: `pyproject.toml` exists and currently lists no dependencies; `.python-version` contains `3.12`; `uv.lock` and `.venv` do not exist.
- Requested verification command: `uv run python -c "import pandas, statsmodels, matplotlib, numpy, scipy, pyarrow; print('Setup OK')"`.
  - Not run because installation is incomplete; no successful import check is claimed.
- No previous-project environment was accessed. No dataset downloaded, analyses run, or model API calls made.

## Project-local Python setup attempt — 2026-11-12

Used the existing project root without rerunning `uv init`. Set these variables only in the PowerShell process used for the attempt:

```powershell
$env:UV_CACHE_DIR = "$PWD\.uv-cache"
$env:UV_PYTHON_INSTALL_DIR = "$PWD\.uv-python"
uv add pandas statsmodels matplotlib numpy scipy pyarrow
```

These session variables must be set again from the project root in future terminal sessions before using uv. Permanent Windows environment variables were not changed.

The installation failed with exit code 2 while trying to obtain CPython 3.12.16. uv tried its download mirror and then GitHub. Final error:

```text
error: Request failed after 3 retries in 11.1s
  cause: Failed to download `https://github.com/astral-sh/python-build-standalone/releases/download/20261026/cpython-3.12.16%2B20261026-x86_64-pc-windows-msvc-install_only_stripped.tar.gz`
  cause: error sending request for url (https://github.com/astral-sh/python-build-standalone/releases/download/20261026/cpython-3.12.16%2B20261026-x86_64-pc-windows-msvc-install_only_stripped.tar.gz)
  cause: client error (Connect)
  cause: tcp connect error
  cause: An attempt was made to access a socket in a way forbidden by its access permissions. (os error 10013)
```

Stopped after this failure without requesting broader permissions. The import verification and version-reporting commands were not run. Python and package versions remain unverified; setup is incomplete. File checks confirmed that `pyproject.toml`, `.uv-cache/`, and `.uv-python/` exist, while `uv.lock` and `.venv/` do not exist. Added `.uv-cache/`, `.uv-python/`, and `.venv/` to `.gitignore`. No previous-project environment was accessed, dataset downloaded, analyses run, or model API calls made.

## User-performed successful installation — 2026-11-12

The user reported completing installation manually in Windows PowerShell inside `C:\Users\arian\Documents\creative-judges`, using:

```powershell
$env:UV_CACHE_DIR = "$PWD\.uv-cache"
$env:UV_PYTHON_INSTALL_DIR = "$PWD\.uv-python"
uv add pandas statsmodels matplotlib numpy scipy pyarrow
```

The user reported that the import test printed `Setup OK`. This successful installation and import verification were performed by the user, not by Codex. This update supersedes the incomplete setup status of the earlier attempts while retaining their history. Exact installed Python and package versions were not supplied in the user's report and were not checked by Codex in this update.

Codex checked only that `pyproject.toml`, `uv.lock`, and `.venv/` now exist; all three were present. Codex did not reinstall packages or rerun the import test.

README.md now explains how to run the existing environment with `.\.venv\Scripts\python.exe`. The two uv session variables must be set again from the project root in future terminal sessions that use uv; invoking the existing interpreter directly does not require them. Permanent Windows environment variables were not changed.

Confirmed that `.gitignore` retains `.venv/`, `.uv-cache/`, and `.uv-python/`. README.md also requires excluding these directories from backups and submission archives; Git ignore rules do not automatically enforce backup exclusions, and no backup tool is configured in this project.

No previous-project environment was accessed, dataset downloaded, analyses run, or model API calls made.

## Project relocation and separate environment rebuild - documented on 30 November 2026

The user renamed the root from `C:\Users\arian\Documents\creative-judges` to `C:\Users\arian\Documents\my-analysis`. Earlier setup entries retain their original paths as historical records.

Codex ran `uv sync --locked --python 3.12.16 --managed-python --no-progress` with fresh `.venv-my-analysis/`, `.uv-python-my-analysis/`, and `.uv-cache-my-analysis/` paths. Sync completed with exit code 0. Python 3.12.16, all six dependency imports and locked versions, the interpreter/base locations, and the editable project source and metadata at the new root passed validation. README.md now uses portable project-root instructions, and .gitignore includes the new directories.

See `verification/environment_rebuild_2026_11_30.txt` for exact commands, output, checks, and status, and `verification/project_path_change_2026_11_30.md` for the old/new path note. The original environment, dependency files, raw/source data, rating pack/key, and `verification/source_pool_audit.txt` were not intentionally changed. No source-pool audit or model scoring was run during this rebuild.
