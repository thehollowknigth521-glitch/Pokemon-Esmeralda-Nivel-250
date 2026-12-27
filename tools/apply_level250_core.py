#!/usr/bin/env python3
"""Apply the audited core level-250 changes to a Pokeemerald-Base-Hispana tree.

Run from the upstream repository root after copying this project into tools/.
Every edit checks an exact expected occurrence count. The script aborts if the
source differs from the audited revision rather than guessing at a new layout.
"""
from pathlib import Path

REPLACEMENTS = {
    "include/constants/pokemon.h": [
        ("#define MIN_LEVEL 1\n#define MAX_LEVEL 100\n",
         "#define MIN_LEVEL 1\n#define MAX_LEVEL 100 // Original content limit for NPCs and wild Pokémon.\n#define MAX_PLAYER_LEVEL 250\n"),
    ],
    "include/pokemon.h": [
        ("    u32 experience:21;\n    u32 nickname11:8; // 11th character of nickname.\n    u32 unused_04:3;\n",
         "    u32 experience:24; // Supports the player's level-250 EXP total.\n    u32 nickname11:8; // 11th character of nickname.\n"),
        ("extern const u32 gExperienceTables[][MAX_LEVEL + 1];",
         "extern const u32 gExperienceTables[][MAX_PLAYER_LEVEL + 1];"),
    ],
    "src/pokemon.c": [
        ("STATIC_ASSERT(MAX_LEVEL <= 100, PokemonSubstruct0_experience_PotentiallTooSmall); // Maximum of ~2 million exp.",
         "STATIC_ASSERT(MAX_PLAYER_LEVEL <= 250, PokemonSubstruct0_experience_TooSmall); // 24-bit EXP supports the level-250 curves.\nSTATIC_ASSERT(11857400 < (1 << 24), PokemonSubstruct0_experience_24BitsTooSmall);"),
        ("while (level <= MAX_LEVEL && gExperienceTables[gSpeciesInfo[species].growthRate][level] <= exp)",
         "while (level <= MAX_PLAYER_LEVEL && gExperienceTables[gSpeciesInfo[species].growthRate][level] <= exp)", 2),
        ("if (expPoints > gExperienceTables[gSpeciesInfo[species].growthRate][MAX_LEVEL])\n    {\n        expPoints = gExperienceTables[gSpeciesInfo[species].growthRate][MAX_LEVEL];",
         "if (expPoints > gExperienceTables[gSpeciesInfo[species].growthRate][MAX_PLAYER_LEVEL])\n    {\n        expPoints = gExperienceTables[gSpeciesInfo[species].growthRate][MAX_PLAYER_LEVEL];"),
        ("&& GetMonData(mon, MON_DATA_LEVEL) != MAX_LEVEL",
         "&& GetMonData(mon, MON_DATA_LEVEL) != MAX_PLAYER_LEVEL"),
        ("else if (dataUnsigned > gExperienceTables[gSpeciesInfo[species].growthRate][MAX_LEVEL])\n                    {\n                        dataUnsigned = gExperienceTables[gSpeciesInfo[species].growthRate][MAX_LEVEL];",
         "else if (dataUnsigned > gExperienceTables[gSpeciesInfo[species].growthRate][MAX_PLAYER_LEVEL])\n                    {\n                        dataUnsigned = gExperienceTables[gSpeciesInfo[species].growthRate][MAX_PLAYER_LEVEL];"),
    ],
    "src/battle_controller_player.c": [
        ("    if (GetBattlerCoordsIndex(battler) == BATTLE_COORDS_DOUBLES || monId != gBattlerPartyIndexes[battler]) // Give exp without moving the expbar.",
         "    if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) >= MAX_PLAYER_LEVEL)\\n    {\\n        gBattlerControllerFuncs[battler] = Controller_WaitForString;\\n        DestroyTask(taskId);\\n        return;\\n    }\\n\\n    if (GetBattlerCoordsIndex(battler) == BATTLE_COORDS_DOUBLES || monId != gBattlerPartyIndexes[battler]) // Give exp without moving the expbar."),
        ("if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) >= MAX_LEVEL)",
         "if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) >= MAX_PLAYER_LEVEL)"),
    ],
    "src/move_relearner.c": [
        ("u32 level = (P_ENABLE_ALL_LEVEL_UP_MOVES ? MAX_LEVEL : GetLevelFromBoxMonExp(mon));",
         "u32 level = (P_ENABLE_ALL_LEVEL_UP_MOVES ? MAX_PLAYER_LEVEL : GetLevelFromBoxMonExp(mon));"),
    ],
    "src/debug.c": [
        ("Debug_HandleInput_Numeric(taskId, 1, MAX_LEVEL, 3)",
         "Debug_HandleInput_Numeric(taskId, 1, MAX_PLAYER_LEVEL, 3)"),
    ],
    "test/test_runner_battle.c": [
        ("INVALID_IF(level == 0 || level > MAX_LEVEL, \"Illegal level: %d\", level);",
         "INVALID_IF(level == 0 || level > MAX_PLAYER_LEVEL, \"Illegal level: %d\", level);"),
    ],
    "src/caps.c": [
        ("    return MAX_LEVEL;\n}\n\nu32 GetSoftLevelCapExpValue",
         "    return MAX_PLAYER_LEVEL;\n}\n\nu32 GetSoftLevelCapExpValue"),
    ],
    "src/pokemon_summary_screen.c": [
        ("if (sum->level < MAX_LEVEL)\n        expToNextLevel = gExperienceTables[gSpeciesInfo[sum->species].growthRate][sum->level + 1] - sum->exp;",
         "if (sum->level < MAX_PLAYER_LEVEL)\n        expToNextLevel = gExperienceTables[gSpeciesInfo[sum->species].growthRate][sum->level + 1] - sum->exp;"),
        ("if (summary->level < MAX_LEVEL)\n    {\n        u32 expBetweenLevels",
         "if (summary->level < MAX_PLAYER_LEVEL)\n    {\n        u32 expBetweenLevels"),
    ],
    "src/battle_interface.c": [
        ("            currLevelExp = gExperienceTables[gSpeciesInfo[species].growthRate][level];\n            currExpBarValue = exp - currLevelExp;\n            maxExpBarValue = gExperienceTables[gSpeciesInfo[species].growthRate][level + 1] - currLevelExp;",
         "            currLevelExp = gExperienceTables[gSpeciesInfo[species].growthRate][level];\n            if (level < MAX_PLAYER_LEVEL)\n            {\n                currExpBarValue = exp - currLevelExp;\n                maxExpBarValue = gExperienceTables[gSpeciesInfo[species].growthRate][level + 1] - currLevelExp;\n            }\n            else\n            {\n                currExpBarValue = 0;\n                maxExpBarValue = 0;\n            }"),
        ("if (level >= MAX_LEVEL)\n", "if (level >= MAX_PLAYER_LEVEL)\n"),
    ],
    "src/daycare.c": [
        ("for (i = 0; i < MAX_LEVEL; i++)",
         "for (i = 0; i < MAX_PLAYER_LEVEL; i++)"),
    ],
}

def replace_exact(source: str, path: Path, old: str, new: str, expected: int = 1) -> str:
    count = source.count(old)
    if count != expected:
        raise SystemExit(f"{path}: se esperaban {expected} coincidencias exactas y se encontraron {count}; no se escribió ningún archivo.")
    return source.replace(old, new)


def main() -> None:
    pending = {}
    for name, edits in REPLACEMENTS.items():
        path = Path(name)
        if not path.is_file():
            raise SystemExit(f"No existe {path}; ejecuta el script desde la raíz del árbol fuente.")
        updated = path.read_text(encoding="utf-8")
        for edit in edits:
            old, new = edit[:2]
            expected = edit[2] if len(edit) == 3 else 1
            updated = replace_exact(updated, path, old, new, expected)
        pending[path] = updated

    # Only write after every file and every expected source fragment validates.
    for path, updated in pending.items():
        path.write_text(updated, encoding="utf-8")
        print(f"Actualizado: {path}")
    print("Cambios base aplicados. Aún hay que extender las tablas de EXP y compilar/probar.")

if __name__ == "__main__":
    main()
