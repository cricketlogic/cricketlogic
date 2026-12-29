# Support

Thanks for using cricketlogic. This guide explains where to get help with turning Cricsheet ball by ball data into a queryable DuckDB warehouse.

## Before opening an issue

- Read the [README](README.md) and the documentation pages under `documentation/docs/`, starting with [installation](documentation/docs/getting-started/installation.md) and [quick start](documentation/docs/getting-started/quick-start.md).
- Check the examples for a workflow close to yours.
- Search the existing issues for the same error, match, or query result.
- Confirm whether the problem is in data loading, an analytical view, the query agents, or the user interface.

## Asking for help

Open an issue in this repository for installation, data loading, DuckDB queries, analytical views, or natural language query questions. Please include:

- The cricketlogic version or commit and your Python version. Run `make info` and include its output. Run `uv run cricketlogic --help` to check the available commands.
- Your operating system and how you installed the project.
- The command or query you ran, with any API keys removed.
- The competition, match, or Cricsheet file involved, where relevant.
- The result you expected, the result you received, and the full error message if there was one.

## Bugs and feature requests

Use an issue to report incorrect calculations, missing or misloaded deliveries, broken views, or agent answers that do not match the data. For feature requests, describe the cricket question you want to answer and the data it needs.

## Security

Please do not post API keys or other credentials in a public issue. If you believe you have found a security problem, follow [SECURITY.md](SECURITY.md) and report it through GitHub private vulnerability reporting instead of opening a public issue.
