# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-21

### Added

- `add` command to log an expense with amount and concept, with optional
  `--date` to backdate it.
- `list` command showing the current week (Monday to Sunday), with
  `--weeks-ago` to view past weeks.
- `summary` command with the weekly total compared against a configurable
  weekly budget.
- `budget` command to show or set the weekly budget.
- `delete` command to remove an expense by id.
- `export` command to write all expenses to a CSV file.
- Local JSON storage at `~/.gastos-hormiga.json`, configurable via the
  `GASTOS_HORMIGA_FILE` environment variable or the `--file` option.
- Unit tests with `unittest`, README in English and Spanish, MIT license.
