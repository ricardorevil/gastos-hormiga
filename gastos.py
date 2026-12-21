#!/usr/bin/env python3
"""gastos-hormiga — track small, recurring expenses from the command line.

"Gastos hormiga" (literally "ant expenses") is a Spanish expression for the
small, everyday purchases — a coffee here, a snack there — that quietly add
up to a surprising amount by the end of the week.

This tool lets you log those expenses in one short command and see a weekly
summary (Monday to Sunday) compared against a weekly budget you configure.

Data is stored locally as JSON. No account, no network, no dependencies
beyond the Python 3 standard library.

Usage examples:
    python3 gastos.py add 45 cafe
    python3 gastos.py add 120.50 "tacos con amigos"
    python3 gastos.py list
    python3 gastos.py summary
    python3 gastos.py budget 1200
    python3 gastos.py delete 3
    python3 gastos.py export gastos.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

DEFAULT_DATA_FILE = Path.home() / ".gastos-hormiga.json"
ENV_VAR = "GASTOS_HORMIGA_FILE"


# ---------------------------------------------------------------------------
# Storage
# ---------------------------------------------------------------------------

def data_file_path(explicit: str | None = None) -> Path:
    """Resolve where the JSON data file lives.

    Priority: explicit --file argument, then the GASTOS_HORMIGA_FILE
    environment variable, then ~/.gastos-hormiga.json.
    """
    if explicit:
        return Path(explicit).expanduser()
    env = os.environ.get(ENV_VAR)
    if env:
        return Path(env).expanduser()
    return DEFAULT_DATA_FILE


def load_data(path: Path) -> dict:
    """Load the data file, returning an empty structure if it doesn't exist."""
    if not path.exists():
        return {"budget": None, "expenses": [], "next_id": 1}
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    data.setdefault("budget", None)
    data.setdefault("expenses", [])
    data.setdefault("next_id", 1)
    return data


def save_data(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


# ---------------------------------------------------------------------------
# Core logic (kept separate from the CLI so it is easy to test)
# ---------------------------------------------------------------------------

def add_expense(data: dict, amount: float, concept: str,
                when: date | None = None) -> dict:
    """Append an expense to *data* and return the created record."""
    if amount <= 0:
        raise ValueError("amount must be greater than zero")
    concept = concept.strip()
    if not concept:
        raise ValueError("concept must not be empty")
    expense = {
        "id": data["next_id"],
        "amount": round(float(amount), 2),
        "concept": concept,
        "date": (when or date.today()).isoformat(),
    }
    data["expenses"].append(expense)
    data["next_id"] += 1
    return expense


def delete_expense(data: dict, expense_id: int) -> dict | None:
    """Remove the expense with *expense_id*. Returns it, or None if absent."""
    for i, expense in enumerate(data["expenses"]):
        if expense["id"] == expense_id:
            return data["expenses"].pop(i)
    return None


def week_bounds(day: date) -> tuple[date, date]:
    """Return (Monday, Sunday) of the week containing *day*."""
    monday = day - timedelta(days=day.weekday())
    return monday, monday + timedelta(days=6)


def expenses_in_week(data: dict, day: date) -> list[dict]:
    """Expenses whose date falls in the Monday–Sunday week of *day*."""
    monday, sunday = week_bounds(day)
    result = []
    for expense in data["expenses"]:
        exp_date = date.fromisoformat(expense["date"])
        if monday <= exp_date <= sunday:
            result.append(expense)
    return sorted(result, key=lambda e: (e["date"], e["id"]))


def weekly_summary(data: dict, day: date) -> dict:
    """Totals for the week of *day*, compared against the weekly budget."""
    expenses = expenses_in_week(data, day)
    total = round(sum(e["amount"] for e in expenses), 2)
    budget = data.get("budget")
    summary = {
        "monday": week_bounds(day)[0],
        "sunday": week_bounds(day)[1],
        "expenses": expenses,
        "count": len(expenses),
        "total": total,
        "budget": budget,
        "remaining": None,
        "over_budget": False,
    }
    if budget is not None:
        summary["remaining"] = round(budget - total, 2)
        summary["over_budget"] = total > budget
    return summary


def export_csv(data: dict, out_path: Path) -> int:
    """Write all expenses to *out_path* as CSV. Returns the row count."""
    expenses = sorted(data["expenses"], key=lambda e: (e["date"], e["id"]))
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["id", "date", "concept", "amount"])
        for expense in expenses:
            writer.writerow([expense["id"], expense["date"],
                             expense["concept"], f"{expense['amount']:.2f}"])
    return len(expenses)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def format_money(amount: float) -> str:
    return f"${amount:,.2f}"


def print_expenses(expenses: list[dict]) -> None:
    if not expenses:
        print("No expenses recorded this week yet.")
        return
    for expense in expenses:
        print(f"  #{expense['id']:<4} {expense['date']}  "
              f"{format_money(expense['amount']):>10}  {expense['concept']}")


def cmd_add(args, data, path) -> int:
    when = None
    if args.date:
        try:
            when = datetime.strptime(args.date, "%Y-%m-%d").date()
        except ValueError:
            print(f"Error: invalid date '{args.date}', use YYYY-MM-DD.",
                  file=sys.stderr)
            return 2
    try:
        expense = add_expense(data, args.amount, " ".join(args.concept), when)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    save_data(path, data)
    print(f"Added #{expense['id']}: {format_money(expense['amount'])} "
          f"{expense['concept']} ({expense['date']})")
    return 0


def cmd_list(args, data, path) -> int:
    day = date.today() - timedelta(weeks=args.weeks_ago)
    monday, sunday = week_bounds(day)
    print(f"Week of {monday.isoformat()} to {sunday.isoformat()}:")
    print_expenses(expenses_in_week(data, day))
    return 0


def cmd_summary(args, data, path) -> int:
    day = date.today() - timedelta(weeks=args.weeks_ago)
    summary = weekly_summary(data, day)
    print(f"Week of {summary['monday'].isoformat()} "
          f"to {summary['sunday'].isoformat()}")
    print_expenses(summary["expenses"])
    print(f"Total: {format_money(summary['total'])} "
          f"in {summary['count']} expense(s)")
    if summary["budget"] is None:
        print("No weekly budget set. Set one with: gastos.py budget 1200")
    elif summary["over_budget"]:
        print(f"Budget: {format_money(summary['budget'])} — "
              f"over by {format_money(-summary['remaining'])}")
    else:
        print(f"Budget: {format_money(summary['budget'])} — "
              f"{format_money(summary['remaining'])} left")
    return 0


def cmd_budget(args, data, path) -> int:
    if args.amount is None:
        if data.get("budget") is None:
            print("No weekly budget set yet.")
        else:
            print(f"Weekly budget: {format_money(data['budget'])}")
        return 0
    if args.amount <= 0:
        print("Error: budget must be greater than zero", file=sys.stderr)
        return 2
    data["budget"] = round(float(args.amount), 2)
    save_data(path, data)
    print(f"Weekly budget set to {format_money(data['budget'])}")
    return 0


def cmd_delete(args, data, path) -> int:
    removed = delete_expense(data, args.id)
    if removed is None:
        print(f"Error: no expense with id {args.id}", file=sys.stderr)
        return 2
    save_data(path, data)
    print(f"Deleted #{removed['id']}: {format_money(removed['amount'])} "
          f"{removed['concept']} ({removed['date']})")
    return 0


def cmd_export(args, data, path) -> int:
    count = export_csv(data, Path(args.output).expanduser())
    print(f"Exported {count} expense(s) to {args.output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gastos.py",
        description="Track small recurring expenses (gastos hormiga) "
                    "and see your weekly total vs. your budget.",
    )
    parser.add_argument(
        "--file", metavar="PATH",
        help="data file path (default: $GASTOS_HORMIGA_FILE or "
             "~/.gastos-hormiga.json)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add an expense, e.g. add 45 cafe")
    p_add.add_argument("amount", type=float, help="amount spent, e.g. 45 or 45.50")
    p_add.add_argument("concept", nargs="+", help="what it was, e.g. cafe")
    p_add.add_argument("--date", metavar="YYYY-MM-DD",
                       help="date of the expense (default: today)")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="list this week's expenses")
    p_list.add_argument("--weeks-ago", type=int, default=0,
                        help="show a past week (1 = last week)")
    p_list.set_defaults(func=cmd_list)

    p_summary = sub.add_parser("summary",
                               help="weekly total vs. your budget")
    p_summary.add_argument("--weeks-ago", type=int, default=0,
                           help="show a past week (1 = last week)")
    p_summary.set_defaults(func=cmd_summary)

    p_budget = sub.add_parser("budget",
                              help="show or set the weekly budget")
    p_budget.add_argument("amount", type=float, nargs="?", default=None,
                          help="weekly budget amount, e.g. 1200")
    p_budget.set_defaults(func=cmd_budget)

    p_delete = sub.add_parser("delete", help="delete an expense by id")
    p_delete.add_argument("id", type=int, help="expense id (see list)")
    p_delete.set_defaults(func=cmd_delete)

    p_export = sub.add_parser("export", help="export all expenses to CSV")
    p_export.add_argument("output", help="output CSV path, e.g. gastos.csv")
    p_export.set_defaults(func=cmd_export)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = data_file_path(args.file)
    data = load_data(path)
    return args.func(args, data, path)


if __name__ == "__main__":
    sys.exit(main())
