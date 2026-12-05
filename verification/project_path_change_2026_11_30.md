# Project path change — documented on 30 November 2026

The user renamed the project root:

- Old root: `C:\Users\arian\Documents\creative-judges`
- New root: `C:\Users\arian\Documents\my-analysis`

The historical `verification/source_pool_audit.txt` is preserved unchanged. Its old working directory and command describe the original audit run; they were not rewritten or replaced. The relative source-file layout and pinned source manifest remain unchanged. This path note does not claim a new source-pool audit run.

See `verification/environment_rebuild_2026_11_30.txt` for the actual environment-rebuild actions, checks, and final status. New environment/storage/cache paths are `.venv-my-analysis/`, `.uv-python-my-analysis/`, and `.uv-cache-my-analysis/`. The old `.venv/`, `.uv-python/`, and `.uv-cache/` are retained; `pyvenv.cfg` was not edited by hand.
