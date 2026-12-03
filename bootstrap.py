"""Set a fresh machine up to run Bookbinding: `just bootstrap`, then `dekit`.

Clones the backend and frontend, installs their dependencies, and writes development
settings for both when they have none. Safe to rerun: it never overwrites a clone or a
settings file that already exists. Standard library only, so it runs the same on Linux,
macOS and Windows.
"""

import secrets
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPOS = {
    "backend": "https://github.com/kent-capstone-2026/backend.git",
    "frontend": "https://github.com/kent-capstone-2026/frontend.git",
}
API_URL = "http://localhost:5080"  # the port `just backend::fastapi` serves on

# Tool -> where to get it. The first group is needed here, the second only by `dekit`.
NEEDED_NOW = {
    "git": "https://git-scm.com/downloads",
    "just": "https://just.systems/man/en/packages.html",
    "uv": "https://docs.astral.sh/uv/getting-started/installation/",
    "bun": "https://bun.sh/docs/installation",
}
NEEDED_TO_RUN = {
    "docker": "https://www.docker.com/products/docker-desktop/ (and start it)",
    "dekit": "https://github.com/pvolok/dekit/releases",
}


def step(message: str) -> None:
    print(f"\n==> {message}", flush=True)


def run(*command: str) -> None:
    # shutil.which finds bun.cmd-style launchers on Windows, which a bare name would miss.
    program = shutil.which(command[0]) or command[0]
    result = subprocess.run([program, *command[1:]], cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"\nFailed: {' '.join(command)}")


def missing(tools: dict[str, str]) -> list[str]:
    return [f"  {name}: {url}" for name, url in tools.items() if shutil.which(name) is None]


def write_backend_env() -> None:
    """A development .env: a fresh AUTH_SECRET (the API won't start without one) and the
    email-only development sign-in, so nothing has to be configured to get in."""
    folder = ROOT / "backend"
    if (folder / ".env").exists() or (folder / ".env.local").exists():
        print("backend: settings already present, left alone")
        return
    lines = []
    for line in (folder / ".env.example").read_text(encoding="utf-8").splitlines():
        if line.startswith("AUTH_SECRET="):
            line = f"AUTH_SECRET={secrets.token_urlsafe(48)}"
        elif line.startswith("AUTH_DEV_LOGIN="):
            line = "AUTH_DEV_LOGIN=true"
        lines.append(line)
    (folder / ".env").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("backend: wrote .env (new AUTH_SECRET, development sign-in on)")


def write_frontend_env() -> None:
    folder = ROOT / "frontend"
    if (folder / ".env").exists() or (folder / ".env.local").exists():
        print("frontend: settings already present, left alone")
        return
    (folder / ".env").write_text(
        f"EXPO_PUBLIC_API_URL={API_URL}\nEXPO_PUBLIC_DEV_LOGIN=true\n", encoding="utf-8"
    )
    print(f"frontend: wrote .env (API at {API_URL}, development sign-in on)")


def main() -> None:
    absent = missing(NEEDED_NOW)
    if absent:
        sys.exit("Install these first, then run `just bootstrap` again:\n" + "\n".join(absent))

    for name, url in REPOS.items():
        if (ROOT / name).is_dir():
            print(f"{name}: already cloned")
        else:
            step(f"Cloning {name}")
            run("git", "clone", url, name)

    step("Installing the backend's Python packages")
    run("just", "backend::setup")
    step("Installing the frontend's packages")
    run("just", "frontend::setup")

    step("Settings")
    write_backend_env()
    write_frontend_env()

    absent = missing(NEEDED_TO_RUN)
    if absent:
        print("\nSet up. Before running `dekit`, install:\n" + "\n".join(absent))
    else:
        print("\nSet up. Make sure Docker is running, then start everything with: dekit")


if __name__ == "__main__":
    main()
