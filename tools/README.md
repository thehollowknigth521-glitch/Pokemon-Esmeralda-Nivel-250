# Herramientas de desarrollo

Estas herramientas son una **capa de cambios fuente en preparación**, no una ROM ni un parche BPS. Están escritas contra la revisión auditada de Pokeemerald-Base-Hispana `74c8121ffd01a27b349975693e18537dade38b34`.

## Aplicar los cambios base

Copia este repositorio dentro de una copia local de la base hispana, conservando la carpeta `tools/`, y ejecuta desde la raíz del árbol fuente:

```sh
python3 tools/apply_level250_core.py
python3 tools/extend_experience_tables.py
```

El primer script aplica reemplazos exactos en:
- `include/constants/pokemon.h`: añade `MAX_PLAYER_LEVEL 250`, conservando `MAX_LEVEL 100` para contenido original.
- `include/pokemon.h`: amplía EXP de 21 a 24 bits y la declaración externa de la tabla.
- `src/pokemon.c`: amplía cálculo de nivel y saturación de EXP; adapta los topes de Caramelo Raro/Caramelo EXP y añade aserción estática para el máximo calculado.
- `src/battle_controller_player.c`: permite que los Pokémon del jugador sigan recibiendo EXP después del nivel 100 y evita repartir EXP a reservas que ya alcanzaron el nivel 250.
- `src/move_relearner.c`, `src/debug.c` y `test/test_runner_battle.c`: amplía los límites de sus herramientas/consultas para contemplar el nivel 250.
- `src/caps.c`: mantiene los topes por medallas y eleva el retorno final a 250.
- `src/pokemon_summary_screen.c` y `src/battle_interface.c`: adapta las barras/consultas de EXP para el nuevo máximo y evita consultar `tabla[251]` al nivel 250.
- `src/daycare.c`: permite procesar hasta 250 subidas.

El segundo script modifica `src/data/pokemon/experience_tables.h`: amplía la dimensión de `gExperienceTables`, conserva los valores originales de 0–100 y añade entradas 101–250 con el coste fijo por curva.

Los scripts abortan si la fuente no coincide con los fragmentos auditados; no intentan adivinar cambios sobre una revisión distinta. El aplicador base no es idempotente: ejecútalo una sola vez sobre una copia limpia.

## Pruebas de vectores matemáticos

```sh
python3 -m unittest tests/test_level250_experience.py
```

Estas pruebas validan los costes constantes y que el máximo calculado cabe en 24 bits. **No** sustituyen la compilación ni las pruebas en emulador.

## Pendiente antes de una ROM jugable

- Terminar la auditoría de los usos restantes de `MAX_LEVEL`, evolución y aprendizaje de movimientos; separar los límites de contenido original del límite del jugador.
- Ejecutar pruebas de guardado y checksum con EXP superior a 21 bits, e intercambios/combates link entre dos copias idénticas del hack. `metLevel` (7 bits) debe seguir reflejando el nivel de procedencia, no el nivel actual.
- Compilar la ROM, ejecutar pruebas de guardado nuevo y probar batallas entre dos copias del hack.
- Verificar que los niveles de NPC y Pokémon salvajes permanecen idénticos a la base.

No se ha ejecutado todavía este conjunto contra un árbol fuente completo, no se ha compilado una ROM y no existe parche BPS.

## Validación automatizada en GitHub Actions

El workflow `.github/workflows/validate-level250.yml` se ejecuta al actualizar las herramientas/pruebas de la rama `dev/nivel-250` o manualmente desde la pestaña **Actions**. Descarga la revisión PBH auditada, instala el toolchain, comprueba sintaxis y pruebas matemáticas, aplica los cambios y compila. No publica la ROM generada como artefacto.
