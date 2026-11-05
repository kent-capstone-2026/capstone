# Bookbinding

Workspace for running the [backend](https://github.com/kent-capstone-2026/backend) and [frontend](https://github.com/kent-capstone-2026/frontend) together.

## Setup

You need [just](https://just.systems) and [dekit](https://github.com/pvolok/dekit). With Nix and direnv, `direnv allow` provides both.

```sh
just bootstrap
```

This clones both repos here. Then follow the README in each one.

## Run

```sh
dekit
```

This starts everything and opens the terminal UI. Press `q` to stop everything or detach.

Closing the terminal leaves tasks running, including the scan worker; run `dekit` again to get back to them. Don't run `dekit` here and in a repo at the same time.
