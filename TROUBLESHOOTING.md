# Troubleshooting

This guide covers common problems when building or querying the cricketlogic DuckDB warehouse. Work through the checks in order and keep the full error message if you need to open an issue.

## The build cannot find the source data

- Confirm that the Cricsheet archive has been downloaded and extracted where the README expects it.
- Check that you are running the command from the repository root.
- Make sure file paths in your configuration point to the extracted YAML files rather than the archive itself.

## Dependencies fail to install

- Use the Python version stated in `pyproject.toml`.
- Recreate the virtual environment if packages were installed with a different Python version.
- Run the documented `uv` sync command again and note the first package that fails, rather than the final summary line.

## A query returns no rows

- Check the competition, season and team names against the values stored in the warehouse. Names must match the source data.
- Remove filters one at a time to find which condition excludes every row.
- Confirm that the build finished successfully before querying. A partial build can leave some analytical views empty.

## DuckDB reports a locked or missing database

- Close other processes that may have the database file open.
- Check that the database path exists and that you have permission to read and write it.
- If the file is corrupt, rebuild the warehouse from the source data instead of editing it by hand.

## Still stuck

Open a GitHub issue with your operating system, Python version, the command you ran, a small example query if relevant and the complete error message. Remove any private paths or credentials before posting.
