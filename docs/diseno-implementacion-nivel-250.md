# Diseño de implementación: nivel 250

## Base de código

- Proyecto fuente: [Pokeemerald-Base-Hispana](https://github.com/ivaantxo/Pokeemerald-Base-Hispana).
- Commit de referencia auditado: `74c8121ffd01a27b349975693e18537dade38b34`.
- La ROM de referencia del usuario coincide con el hash publicado por esa base; la ROM no se incorpora a este repositorio.
- Desarrollo en `dev/nivel-250`.

## Decisiones funcionales

1. El límite de nivel del jugador será 250.
2. Los límites por medallas existentes se conservan durante la aventura. Una vez superado el último límite de la historia, el límite pasa a 250.
3. Los niveles de entrenadores NPC y Pokémon salvajes siguen limitados por el máximo original de 100.
4. Cada curva de experiencia conserva sus valores originales hasta el nivel 100. Para cada nivel posterior, el coste de experiencia entre niveles será constante e igual a la diferencia entre los niveles 99 y 100 de esa curva.
5. Se requiere partida nueva. No se promete compatibilidad con partidas anteriores.
6. El intercambio y los combates entre jugadores deberán admitir Pokémon por encima del nivel 100 en esta misma modificación; no se promete compatibilidad con juegos oficiales.

## Valores de experiencia

Los valores siguientes salen de las fórmulas de las seis curvas de la tabla original. El incremento constante después del nivel 100 es el coste original de 99 a 100.

| Curva | EXP nivel 99 | EXP nivel 100 | Incremento por nivel 101–250 | EXP nivel 250 |
|---|---:|---:|---:|---:|
| Medium Fast | 970.299 | 1.000.000 | 29.701 | 5.455.150 |
| Erratic | 591.882 | 600.000 | 8.118 | 1.817.700 |
| Fluctuating | 1.571.884 | 1.640.000 | 68.116 | 11.857.400 |
| Medium Slow | 1.027.103 | 1.059.860 | 32.757 | 5.973.410 |
| Fast | 776.239 | 800.000 | 23.761 | 4.364.150 |
| Slow | 1.212.873 | 1.250.000 | 37.127 | 6.819.050 |

El máximo requerido es 11.857.400 EXP, que cabe en 24 bits sin signo (máximo 16.777.215).

## Cambios técnicos previstos

### Representación y curvas de experiencia

- Mantener `MAX_LEVEL = 100` como límite del contenido NPC/salvaje y añadir una constante separada `MAX_PLAYER_LEVEL = 250`.
- Ampliar `PokemonSubstruct0.experience` de 21 a 24 bits. El campo `nickname11` conserva sus 8 bits y se eliminan los 3 bits reservados contiguos; el substruct no debe cambiar de tamaño.
- Cambiar la dimensión de `gExperienceTables` para contener niveles 0–250. Las seis curvas deben conservar exactamente sus valores de 0–100 y extenderse con su incremento fijo.
- Actualizar las aserciones estáticas de capacidad y comprobar el tamaño de las estructuras.

### Cálculo y progresión

- Ampliar `GetLevelFromMonExp` y `GetLevelFromBoxMonExp` para reconocer experiencia hasta el nivel 250.
- Revisar `TryIncrementMonLevel`, los límites por medallas, caramelos raros, guardería y cualquier saturación de EXP para que los Pokémon del jugador puedan progresar hasta 250.
- Mantener los niveles de generación de NPC y encuentros salvajes limitados a 100. No sustituir a ciegas todos los usos de `MAX_LEVEL`.

### Interfaz y combate

- Revisar las barras de EXP del combate y la pantalla de datos para evitar accesos fuera de rango al consultar el siguiente nivel cuando el Pokémon esté en nivel 250.
- Revisar los cálculos de estadísticas, evolución, aprendizaje de movimientos, experiencia de combate, guardería, intercambios y serialización de combates/conexiones.
- Confirmar que los campos de nivel transmitidos por los protocolos de combate e intercambio admiten 250 y que no hay validaciones que rechacen niveles superiores a 100.

## Riesgos y pruebas obligatorias

- Verificar que el formato de guardado nuevo persiste y recupera correctamente EXP de 24 bits y Pokémon de nivel 250.
- Probar los seis grupos de crecimiento en niveles 99, 100, 101, 249 y 250.
- Probar la transición 99→100 y comprobar que el coste 100→101 es exactamente el mismo.
- Probar que un Pokémon salvaje y un Pokémon de entrenador generados con los datos originales nunca superan nivel 100.
- Probar caramelos raros, guardería, estadísticas, barras de EXP y combate entre dos jugadores con niveles superiores a 100.
- Compilar la ROM y probarla en emulador/hardware antes de publicar un parche BPS.

## Estado

Diseño técnico documentado. Todavía no hay cambios de código compilados ni parche BPS. La siguiente fase es implementar por etapas y validar cada subsistema.
