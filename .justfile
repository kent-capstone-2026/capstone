# Recipes are single commands that mean the same in sh and PowerShell (Windows).
set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

mod? backend
mod? frontend

# Clone both repos, install their dependencies and write development settings.
# Safe to rerun. Needs git, uv and bun; see the README.
bootstrap:
    uv run --no-project bootstrap.py
