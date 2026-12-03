"""Set a fresh machine up to run Bookbinding: `just bootstrap`, then `dekit`.

Clones the backend and frontend, installs their dependencies, and writes development
settings for both when they have none. Safe to rerun: it never overwrites a clone or a
settings file that already exists. Standard library only, so it runs the same on Linux,
macOS and Windows.
"""

import re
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

# Everything needed to set up and then run the stack, with where to get it.
TOOLS = {
    "git": "https://git-scm.com/downloads",
    "just": "https://just.systems/man/en/packages.html",
    "uv": "https://docs.astral.sh/uv/getting-started/installation/",
    "bun": "https://bun.sh/docs/installation",
    "docker": "https://www.docker.com/products/docker-desktop/ (Docker Desktop on macOS and Windows)",
    "dekit": "https://github.com/pvolok/dekit/releases",
}
# The justfiles use `[parallel]`, which older versions of just reject.
JUST_MINIMUM = (1, 42, 0)


def step(message: str) -> None:
    print(f"\n==> {message}", flush=True)


def run(*command: str) -> None:
    # shutil.which finds bun.cmd-style launchers on Windows, which a bare name would miss.
    program = shutil.which(command[0]) or command[0]
    result = subprocess.run([program, *command[1:]], cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"\nFailed: {' '.join(command)}")


def output(*command: str) -> str | None:
    """What a command prints, or None when it fails, hangs or isn't there."""
    program = shutil.which(command[0])
    if program is None:
        return None
    try:
        result = subprocess.run(
            [program, *command[1:]], capture_output=True, text=True, timeout=20
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 else None


def check_tools() -> None:
    """Stop before touching anything unless every tool is installed, saying which are not."""
    problems = [
        f"  - {name} is not installed.\n      Get it: {url}"
        for name, url in TOOLS.items()
        if shutil.which(name) is None
    ]

    if shutil.which("just"):
        found = re.search(r"(\d+)\.(\d+)\.(\d+)", output("just", "--version") or "")
        if found and tuple(map(int, found.groups())) < JUST_MINIMUM:
            wanted = ".".join(map(str, JUST_MINIMUM))
            problems.append(
                f"  - just {found.group()} is too old; {wanted} or newer is needed.\n"
                f"      Update it: {TOOLS['just']}"
            )
    if shutil.which("docker") and output("docker", "compose", "version") is None:
        problems.append(
            "  - Docker is installed, but `docker compose` does not work.\n"
            "      Install Docker Desktop, or the Compose plugin: https://docs.docker.com/compose/install/"
        )

    if problems:
        count = "One thing is" if len(problems) == 1 else f"{len(problems)} things are"
        sys.exit(
            f"\n{count} missing before Bookbinding can be set up:\n\n"
            + "\n".join(problems)
            + "\n\nNothing was changed. Install what is listed (open a new terminal"
            " afterwards so it is found), then run `just bootstrap` again.\n"
        )
    print("All tools found: " + ", ".join(TOOLS))


def docker_running() -> bool:
    return output("docker", "info") is not None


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
    check_tools()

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

    if docker_running():
        print("\nSet up. Start everything with: dekit")
    else:
        print("\nSet up. Docker is installed but not running: start it, then run: dekit")


if __name__ == "__main__":
    main()
