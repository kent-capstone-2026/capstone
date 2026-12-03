# Recipes are single commands that mean the same in sh and PowerShell (Windows).
set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

mod? backend
mod? frontend

# Clone both repos, install their dependencies and write development settings.
# Safe to rerun. It first checks that every tool in the README is installed and says which
# are not; uv runs that check, so its own absence is caught here.
bootstrap:
    {{ require("uv") }} run --no-project bootstrap.py
