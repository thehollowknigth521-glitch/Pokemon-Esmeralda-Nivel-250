#!/usr/bin/env python3
"""Extend pokeemerald-expansion's six EXP tables to player level 250.

Run from the upstream project root:
    python3 tools/extend_experience_tables.py

The script preserves every original initializer through level 100 and appends
constant EXP values using that growth curve's original 99->100 increment.
It is intentionally idempotent and refuses unknown table layouts.
"""
from pathlib import Path
import re

TABLE = Path("src/data/pokemon/experience_tables.h")
PLAYER_MAX_LEVEL = 250

# Values are the original level-100 totals and original 99->100 increments.
GROWTH = {
    "Medium Fast": (1_000_000, 29_701),
    "Erratic": (600_000, 8_118),
    "Fluctuating": (1_640_000, 68_116),
    "Medium Slow": (1_059_860, 32_757),
    "Fast": (800_000, 23_761),
    "Slow": (1_250_000, 37_127),
}


def extend(text: str) -> str:
    declaration = "const u32 gExperienceTables[][MAX_LEVEL + 1]"
    replacement = "const u32 gExperienceTables[][MAX_PLAYER_LEVEL + 1]"
    if replacement in text:
        already_extended = True
    elif declaration in text:
        already_extended = False
        text = text.replace(declaration, replacement, 1)
    else:
        raise SystemExit("No se reconoce la declaración original de gExperienceTables.")

    pattern = re.compile(
        r"(\{\s*// (Medium Fast|Erratic|Fluctuating|Medium Slow|Fast|Slow)\s*\n)"
        r"(.*?)"
        r"(\n\s*\})",
        re.DOTALL,
    )
    found = list(pattern.finditer(text))
    if len(found) != 6:
        raise SystemExit(f"Se esperaban 6 curvas de experiencia y se encontraron {len(found)}.")

    for match in reversed(found):
        name = match.group(2)
        body = match.group(3)
        level_100, increment = GROWTH[name]
        if "[250]" in body:
            continue
        if already_extended:
            raise SystemExit(f"La curva {name} parece parcialmente modificada; revisión manual necesaria.")
        additions = []
        for level in range(101, PLAYER_MAX_LEVEL + 1):
            exp = level_100 + increment * (level - 100)
            additions.append(f"        [{level}] = {exp:,}".replace(",", "") + ",")
        new_body = body.rstrip() + "\n" + "\n".join(additions)
        text = text[:match.start()] + match.group(1) + new_body + match.group(4) + text[match.end():]

    return text


def main() -> None:
    original = TABLE.read_text(encoding="utf-8")
    updated = extend(original)
    if updated == original:
        print("Las tablas ya estaban extendidas; no se hicieron cambios.")
        return
    TABLE.write_text(updated, encoding="utf-8")
    print(f"Tablas extendidas hasta el nivel {PLAYER_MAX_LEVEL}: {TABLE}")


if __name__ == "__main__":
    main()
