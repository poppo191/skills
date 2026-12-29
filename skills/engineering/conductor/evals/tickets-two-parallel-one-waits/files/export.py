"""Text exports of ledger entries: (date, cents, note)."""


def to_csv(entries):
    lines = ["date,cents,note"]
    for date, cents, note in entries:
        lines.append(f"{date},{cents},{note}")
    return "\n".join(lines) + "\n"
