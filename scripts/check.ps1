$ErrorActionPreference = "Stop"

Write-Host "== Lint =="
uv run ruff check .

Write-Host "== Format check =="
uv run ruff format --check .

Write-Host "== Unit tests =="
uv run pytest -q
