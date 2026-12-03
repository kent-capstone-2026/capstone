# Bookbinding

Workspace for running the [backend](https://github.com/kent-capstone-2026/backend) and [frontend](https://github.com/kent-capstone-2026/frontend) together.

## Setup

Works on Linux, macOS and Windows. Install these first:

- [git](https://git-scm.com/downloads)
- [just](https://just.systems/man/en/packages.html)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (it brings its own Python)
- [bun](https://bun.sh/docs/installation)
- [dekit](https://github.com/pvolok/dekit/releases)
- Docker ([Docker Desktop](https://www.docker.com/products/docker-desktop/) on macOS and Windows), and have it running

With Nix and direnv, `direnv allow` provides just, uv and dekit.

```sh
just bootstrap
```

This clones both repos here, installs the backend's Python packages into `backend/.venv` and
the frontend's packages, and writes development settings (`backend/.env`, `frontend/.env`)
when there are none. It is safe to run again and never overwrites existing settings.

Those settings are enough to open the app and sign in: choose the development sign-in and
type any email, or sign up with email and password (the six-digit code is printed in the
`backend/api` task's output). Shelf scanning, Google sign-in and recommendations need keys
and data that are not in the repos; see `backend/README.md`.

## Run

```sh
dekit
```

This starts the database, the API (http://localhost:5080), the scan worker and the Expo dev
server, and opens the terminal UI. In the `frontend/react-native` task press `w` to open the
app in a browser. Press `q` to stop everything or detach.

Closing the terminal leaves tasks running, including the scan worker; run `dekit` again to get back to them. Don't run `dekit` here and in a repo at the same time.
