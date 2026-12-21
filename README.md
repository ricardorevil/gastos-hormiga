# gastos-hormiga

Track your small, recurring expenses from the command line — in one short
command, with no account and no dependencies.

*Versión en español: [README.es.md](README.es.md)*

## Why this exists

In Spanish, **"gastos hormiga"** ("ant expenses") are the small, everyday
purchases — a coffee here, a snack there, a ride you didn't plan — that seem
harmless one by one but quietly add up to a surprising amount by the end of
the week or the month.

Most budgeting apps are heavy: accounts, bank connections, categories,
dashboards. But the habit that actually works is tiny: write the expense down
the moment it happens, in a few seconds, and look at your weekly total
against a budget you chose. That is all this tool does.

- Log an expense in one short command: `gastos.py add 45 cafe`
- See your week (Monday to Sunday) and how much of your weekly budget is left
- Your data stays on your computer, in a plain JSON file you own
- Pure Python 3 standard library — nothing to install

## Requirements

- Python 3.10 or newer

## Installation

Clone the repository and run the script directly:

```bash
git clone https://github.com/<your-username>/gastos-hormiga.git
cd gastos-hormiga
python3 gastos.py --help
```

Optionally, make it available from anywhere with an alias:

```bash
alias gastos="python3 /path/to/gastos-hormiga/gastos.py"
```

## Usage

### Add an expense

```bash
python3 gastos.py add 45 cafe
python3 gastos.py add 120.50 "tacos con amigos"
python3 gastos.py add 60 refresco --date 2026-12-20   # backdate an expense
```

### Set your weekly budget

```bash
python3 gastos.py budget 1200
python3 gastos.py budget        # show the current budget
```

### List this week's expenses

```bash
python3 gastos.py list
python3 gastos.py list --weeks-ago 1   # last week
```

### Weekly summary

```bash
python3 gastos.py summary
```

Example output:

```
Week of 2026-12-21 to 2026-12-27
  #1    2026-12-21     $45.00  cafe
  #2    2026-12-22    $120.50  tacos con amigos
Total: $165.50 in 2 expense(s)
Budget: $1,200.00 — $1,034.50 left
```

### Delete an expense

Use the id shown by `list`:

```bash
python3 gastos.py delete 2
```

### Export to CSV

```bash
python3 gastos.py export gastos.csv
```

## Where is my data?

By default, expenses are stored in `~/.gastos-hormiga.json`. You can change
the location with the `GASTOS_HORMIGA_FILE` environment variable or the
`--file` option:

```bash
GASTOS_HORMIGA_FILE=~/Documents/gastos.json python3 gastos.py list
python3 gastos.py --file ~/Documents/gastos.json list
```

The file is plain JSON, so you can read it, back it up, or process it with
any other tool.

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

Issues and pull requests are welcome. Keep it simple: the goal of this
project is a tool so small you actually use it every day.

## License

MIT — see [LICENSE](LICENSE).
