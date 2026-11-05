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
dekit up      # start everything
dekit attach  # open the terminal UI
dekit down    # stop everything
```

Tasks keep running after you close the terminal, including the scan worker, so run `dekit down` when you're done. Don't run `dekit up` here and in a repo at the same time.
