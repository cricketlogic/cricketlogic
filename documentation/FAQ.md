# CricketLogic FAQ

## What is in this repository?

The repository contains the `cricketlogic` Python package, the `cricketlogic-ui` interface, examples, tests and MkDocs documentation under `documentation`.

## Where should I start?

Read the README for installation and usage, then run one of the examples before you write your own code. Project metadata and dependencies are declared in `pyproject.toml`, with `uv.lock` locking the resolved versions.

## How do I build the documentation?

The documentation site is configured in `documentation/mkdocs.yml`. Follow the README for the exact command, and preview the site locally before you open a pull request that changes docs.

## How do I run the checks?

Use the targets in the `Makefile` and the test suite in `tests`. If a target fails on a clean checkout, report the command, your Python version and the full output.

## Should I edit the lock file by hand?

No. Change dependencies through the project tooling so `pyproject.toml` and `uv.lock` stay in step, and explain any dependency change in your pull request.

## What should I include in a bug report?

Include your operating system, Python version, the smallest example that reproduces the problem, what you expected, what happened and the full error message.
