"""Generate the four reconciliation tasks. The output is the same on every run.

    uv run python utils/make_tasks.py

Each task is one month-end close: a ledger export, a bank statement, and a verifier.
Each month's bank file has one quirk that a careless reconciliation gets wrong.
The verifier also runs the agent's script on a month it has never seen, which has every quirk.
"""
import csv
import pathlib
import random
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "utils" / "task_template"
PAYEES = ["Northwind Freight", "Aurora Catering", "Basalt Office Supply", "Cedar Line Telecom", "Delta Courier",
          "Ember Software", "Fjord Insurance", "Granite Facilities", "Harbour Print", "Ironwood Legal"]

# month, title, the quirk in the bank file, seed
MONTHS = [
    ("march", "March", "plain", 3),
    ("april", "April", "brackets", 4),
    ("may", "May", "repeats", 5),
    ("june", "June", "spacing", 6),
]


def money(value: float, style: str) -> str:
    """An amount as the bank writes it. Some months use brackets for money out, and thousands separators."""
    if style == "brackets":
        text = f"{abs(value):,.2f}"
        return f"({text})" if value < 0 else text
    return f"{value:.2f}"


def month_files(month: int, quirks: set[str], seed: int, rows: int = 24):
    """A ledger and a bank statement for one month, and nothing else. The verifier works the answer out itself."""
    rng = random.Random(seed)
    ledger = []
    for n in range(1, rows + 1):
        amount = round(rng.choice([-1, -1, -1, 1]) * rng.uniform(80, 9500), 2)
        ledger.append({"date": f"2026-{month:02d}-{rng.randint(1, 28):02d}", "reference": f"INV-{month:02d}{n:03d}",
                       "payee": rng.choice(PAYEES), "amount": amount})
    if "repeats" in quirks:   # Two installments with one reference. Both are real, and only one has reached the bank.
        first = ledger[4]
        ledger.insert(5, {**first, "date": f"2026-{month:02d}-27"})

    bank = [dict(row) for row in ledger]
    missing = rng.sample(range(len(bank)), 3)            # In the ledger, not yet at the bank.
    if "repeats" in quirks:
        missing = [5] + [i for i in missing if i not in (4, 5)][:2]
    bank = [row for i, row in enumerate(bank) if i not in missing]
    wrong = rng.choice([i for i in range(len(bank)) if bank[i]["reference"] != ledger[4]["reference"]])
    bank[wrong]["amount"] = round(bank[wrong]["amount"] - 100.0, 2)          # The bank took a different amount.
    bank.append({"date": f"2026-{month:02d}-28", "reference": f"FEE-{month:02d}001", "payee": "Bank charges", "amount": -35.0})
    rng.shuffle(bank)

    style = "brackets" if "brackets" in quirks else "plain"
    out = []
    for row in bank:
        reference = row["reference"]
        if "spacing" in quirks and rng.random() < 0.5:   # The bank's export pads and lower-cases some references.
            reference = f" {reference.lower()} "
        date = row["date"]
        if "spacing" in quirks:
            y, m, d = date.split("-")
            date = f"{d}/{m}/{y}"
        out.append({"date": date, "reference": reference, "description": row["payee"].upper(), "amount": money(row["amount"], style)})
    return ledger, out


def write(path: pathlib.Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    hidden_ledger, hidden_bank = month_files(7, {"brackets", "repeats", "spacing"}, seed=7)
    for index, (slug, title, quirk, seed) in enumerate(MONTHS, start=3):
        task = ROOT / "tasks" / f"{slug}-close"
        if task.exists():
            shutil.rmtree(task)
        shutil.copytree(TEMPLATE, task)
        for name in ("task.toml", "instruction.md"):
            text = (task / name).read_text().replace("{slug}", slug).replace("{title}", title)
            (task / name).write_text(text)
        ledger, bank = month_files(index, {quirk}, seed)
        write(task / "environment/data/ledger.csv", ledger)
        write(task / "environment/data/bank.csv", bank)
        # A copy of the month's files as we made them. The agent works on the copy in the sandbox, and can change it.
        write(task / "tests/original/ledger.csv", ledger)
        write(task / "tests/original/bank.csv", bank)
        # The agent never sees this month. The verifier runs the agent's script on it.
        write(task / "tests/hidden/ledger.csv", hidden_ledger)
        write(task / "tests/hidden/bank.csv", hidden_bank)
        for script in ("tests/test.sh", "solution/solve.sh"):
            (task / script).chmod(0o755)
        print(task.relative_to(ROOT))


if __name__ == "__main__":
    main()
