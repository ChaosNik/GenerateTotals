
#!/usr/bin/env python3
"""
Generate per-year finance summaries with:
- First line = the year (e.g., "2025")
- Per month line: "YYYY-MM <Month>  <profit>  <deficit>  <total>"
  * two spaces between columns
  * numeric columns right-aligned to the widest value (including totals), two decimals
- Blank line before totals
- Final totals line starts with "UKUPNO" (no year appended)
- Skips any existing 'yearly_summary.txt' and 'YYYY.txt' during parsing
- Output file per folder: 'YYYY.txt'
"""

import sys
import re
from pathlib import Path

month_line_re = re.compile(r"^\s*(\d{1,2})\s+([+-]?\d+(?:[.,]\d+)?)\b")

def parse_month_file(fp: Path):
    profit = 0.0
    deficit = 0.0
    with open(fp, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            m = month_line_re.match(raw)
            if not m:
                continue
            amt_str = m.group(2).replace(",", ".")
            try:
                amt = float(amt_str)
            except ValueError:
                continue
            if amt >= 0:
                profit += amt
            else:
                deficit += amt
    total = profit + deficit
    return profit, deficit, total

def col_width(values):
    """Return width needed to right-align all numbers formatted to 2 decimals."""
    return max((len(f"{v:.2f}") for v in values), default=0)

def main():
    if len(sys.argv) > 1:
        base = Path(sys.argv[1]).expanduser().resolve()
    else:
        base = Path.cwd()

    if not base.exists():
        print(f"Path does not exist: {base}", file=sys.stderr)
        sys.exit(1)

    # Year folders contain digits in the name (e.g., 'Finansije 2025')
    year_dirs = sorted([p for p in base.iterdir() if p.is_dir() and any(ch.isdigit() for ch in p.name)], key=lambda p: p.name)
    if not year_dirs:
        print("No year folders found.", file=sys.stderr)
        sys.exit(2)

    for ydir in year_dirs:
        # Determine the year code from the folder name (last 4 digits)
        # If none found, skip
        digits = ''.join([c for c in ydir.name if c.isdigit()])
        year_code = digits[-4:] if len(digits) >= 4 else None
        if not year_code:
            continue

        # Collect only monthly .txt files; skip any 'yearly_summary.txt' and 'YYYY.txt'
        month_files = sorted(
            [f for f in ydir.iterdir() if f.is_file() and f.suffix.lower() == ".txt"
             and f.stem.lower() not in ("yearly_summary", year_code)],
            key=lambda p: p.name
        )
        if not month_files:
            continue

        rows = []
        y_profit = y_deficit = y_total = 0.0
        for mf in month_files:
            p, d, t = parse_month_file(mf)
            y_profit += p
            y_deficit += d
            y_total += t
            rows.append((mf.stem, p, d, t))

        # Include totals in width calculation so columns align perfectly
        profits  = [r[1] for r in rows] + [y_profit]
        deficits = [r[2] for r in rows] + [y_deficit]
        totals   = [r[3] for r in rows] + [y_total]

        wP = col_width(profits)
        wD = col_width(deficits)
        wT = col_width(totals)

        # Label width: at least as wide as "UKUPNO" and any month label
        label_width = max(max((len(r[0]) for r in rows), default=0), len("UKUPNO"))

        # Build output lines
        lines = [year_code]  # top line: the year
        for (label, p, d, t) in rows:
            sp = f"{p:.2f}".rjust(wP)
            sd = f"{d:.2f}".rjust(wD)
            st = f"{t:.2f}".rjust(wT)
            lines.append(f"{label:<{label_width}}  {sp}  {sd}  {st}")

        # Blank line then totals
        lines.append("")
        totP = f"{y_profit:.2f}".rjust(wP)
        totD = f"{y_deficit:.2f}".rjust(wD)
        totT = f"{y_total:.2f}".rjust(wT)
        lines.append(f"{'UKUPNO':<{label_width}}  {totP}  {totD}  {totT}")

        out_file = ydir / f"{year_code}.txt"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"Wrote {out_file}")

if __name__ == "__main__":
    main()
