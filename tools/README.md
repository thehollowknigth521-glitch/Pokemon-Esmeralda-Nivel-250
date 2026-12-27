# Herramientas de desarrollo

## Extender las tablas de experiencia

Con una copia local de `Pokeemerald-Base-Hispana` en la revisión auditada, copia este repositorio o el script a la raíz de la base y ejecuta:

```sh
python3 tools/extend_experience_tables.py
```

El script modifica `src/data/pokemon/experience_tables.h`:
- amplía la dimensión de `gExperienceTables` a `MAX_PLAYER_LEVEL + 1`;
- conserva los valores originales de los niveles 0–100;
- añade los niveles 101–250 como inicializadores designados, con incremento constante por curva.

Antes de compilar, debe añadirse `MAX_PLAYER_LEVEL 250` a `include/constants/pokemon.h`. El script no realiza todavía los cambios restantes de representación de EXP, cálculo de nivel, topes, interfaz, combate ni guardado.

Pruebas de los vectores de referencia:

```sh
python3 -m unittest tests/test_level250_experience.py
```

Este generador es una primera pieza del trabajo, no una implementación completa ni un parche jugable.
