# Auditoría técnica inicial

Fecha de auditoría: 2026-12-27

## Compatibilidad de la ROM española

La base **Pokeemerald Base Hispana** declara en `rom.sha1`:

```
FE1558A3DCB0360AB558969E09B690888B846DD9  pokeemerald_es.gba
```

Coincide exactamente con la ROM de referencia del proyecto (SHA-1 `fe1558a3dcb0360ab558969e09b690888b846dd9`). Esto convierte a PBH en una base técnicamente adecuada para investigar la edición BPES, en lugar de partir de la descompilación inglesa sin adaptar.

Repositorio upstream: https://github.com/ivaantxo/Pokeemerald-Base-Hispana

## Hallazgos relevantes

1. `include/constants/pokemon.h` define actualmente `MAX_LEVEL 100`.
2. `include/pokemon.h` almacena el nivel actual de un Pokémon en un campo `u8 level`; ese campo puede representar 250.
3. En `include/pokemon.h`, `PokemonSubstruct0` reserva actualmente 21 bits para `experience`, 8 bits para `nickname11` y 3 bits sin uso. Los 32 bits están distribuidos en ese orden; los 3 bits sin uso no están contiguos a `experience`.
4. `src/pokemon.c` contiene una aserción que impide superar el límite de 21 bits: `STATIC_ASSERT(MAX_LEVEL <= 100, ...)`.
5. `src/data/pokemon/experience_tables.h` define las tablas de experiencia con tamaño `MAX_LEVEL + 1`; las seis curvas se calculan mediante fórmulas.
6. Las rutinas de cálculo de nivel, caramelos raros, guardería, pantalla de resumen y barra de experiencia de combate indexan esas tablas. No basta con cambiar la constante.

## Diseño de experiencia propuesto

La petición es que el coste de cada nivel posterior al 100 sea constante e igual al coste del nivel 99→100 de la curva de crecimiento del Pokémon.

La auditoría numérica de las fórmulas actuales muestra que la curva fluctuante es la que más experiencia acumularía bajo esa regla:

- Experiencia al nivel 100: 1.640.000
- Coste de 99→100: 68.116
- Experiencia total calculada al nivel 250: 11.857.400

Ese total necesita 24 bits (máximo representable: 16.777.215), por lo que los 21 bits actuales no bastan. Una opción es reorganizar los 32 bits para que `experience` use 24 bits y `nickname11` 8 bits, eliminando los 3 bits sin uso. Esto conserva el tamaño total de ese bloque, pero cambia la disposición binaria y por tanto el formato de los datos Pokémon guardados.

**Decisión acordada:** el usuario acepta que el hack requiera una partida nueva. No se priorizará la migración ni la compatibilidad con partidas guardadas originales. La implementación deberá inicializar y guardar correctamente el nuevo formato desde cero, y documentar claramente que los guardados antiguos no son compatibles.

Las fórmulas de niveles 1–100 deben conservarse sin cambios. Para 101–250, cada entrada nueva sería la anterior más `EXP(100) - EXP(99)` para la curva correspondiente.

## Riesgos y trabajo pendiente

- Implementar el nuevo campo de experiencia de 24 bits y comprobar la serialización, los checksums y la carga/guardado de una partida nueva.
- Separar el límite de progresión del Pokémon del jugador del límite de generación de NPC y encuentros salvajes. Un cambio global de `MAX_LEVEL` puede alterar funciones que usan ese valor para generar niveles de contenido original.
- Auditar todos los lugares donde se compara con `MAX_LEVEL` o se indexa la experiencia, especialmente el nivel 250 para evitar accesos fuera de rango al calcular el siguiente nivel.
- Revisar los límites de nivel de movimientos aprendidos, evoluciones, caramelos raros, guardería, intercambio y pantalla de resumen.
- Confirmar que el protocolo de combate por cable/inalámbrico y las estructuras de batalla aceptan niveles 101–250. Que el campo sea `u8` no garantiza por sí solo que todos los formatos de comunicación lo sean.
- Mantener sin cambios los niveles definidos en los datos de Pokémon salvajes y entrenadores NPC; no aplicar el nuevo límite a la generación de sus equipos.
- La base de expansión indica que su multijugador es entre juegos construidos sobre pokeemerald-expansion y no es compatible con los juegos oficiales. Por tanto, los combates humanos previstos serán entre copias del mismo hack, salvo que se diseñe y pruebe expresamente otra compatibilidad.
- Compilar, ejecutar pruebas automatizadas y probar en emulador/hardware antes de generar el parche BPS.

## Estado

Rama de desarrollo creada: `dev/nivel-250`. La decisión sobre guardados está documentada. **Todavía no hay implementación ni parche compilado.** Esta auditoría identifica una ruta viable para empezar el desarrollo, pero el cambio de experiencia, los límites separados y los combates todavía necesitan implementación y pruebas.

## Segunda pasada: flujo real de nivel y experiencia (commit upstream auditado)

Se inspeccionaron directamente `src/pokemon.c`, `include/pokemon.h`, `include/constants/pokemon.h` y `src/data/pokemon/experience_tables.h` en el commit upstream `74c8121ffd01a27b349975693e18537dade38b34`.

Hallazgos adicionales confirmados:

1. `GetLevelFromMonExp` y `GetLevelFromBoxMonExp` recorren la tabla solo hasta `MAX_LEVEL`. Aunque se amplíe la tabla, ambas rutinas seguirán devolviendo como máximo 100 hasta cambiar ese límite por el nuevo tope de Pokémon del jugador.
2. `TryIncrementMonLevel` recorta explícitamente la experiencia a `gExperienceTables[...][MAX_LEVEL]`. También compara el siguiente nivel con `GetCurrentLevelCap()`. Hay que cambiar el primer límite al nuevo máximo de jugador, conservando intacto el sistema de medallas/progresión que devuelve `GetCurrentLevelCap()`.
3. `src/daycare.c` contiene un bucle limitado por `MAX_LEVEL`; debe revisarse para que la guardería pueda procesar hasta 250 niveles sin cambiar los niveles configurados de Pokémon salvajes o entrenadores.
4. La declaración de `gExperienceTables` y su declaración externa en `include/pokemon.h` deben usar exactamente la misma dimensión basada en el nuevo máximo. El generador de tablas por sí solo no actualiza la declaración externa.
5. `PokemonSubstruct3` guarda `metLevel` en 7 bits y existe una aserción `STATIC_ASSERT(MAX_LEVEL < (1 << 7), ...)`. No es equivalente al nivel actual, pero debe auditarse: un Pokémon originado o recibido mediante intercambio con nivel de encuentro superior a 127 no cabe en ese campo. No debe ampliarse a ciegas sin rediseñar el empaquetado de ese substruct.
6. La estructura de Pokémon en el equipo tiene `u8 level`, así que el nivel actual 250 cabe sin aumentar el tamaño de `struct Pokemon`. Esto no prueba todavía que las estructuras de batalla, paquetes de comunicación, textos y gráficos acepten el valor.

### Corrección importante sobre el empaquetado de experiencia

Los campos de `PokemonSubstruct0` ocupan actualmente 32 bits en total: `experience:21`, `nickname11:8` y `unused_04:3`. Una redistribución a `experience:24` y `nickname11:8` elimina los 3 bits no usados y conserva el tamaño del substruct. El cambio altera la interpretación binaria de los datos guardados, coherente con la decisión de exigir una partida nueva.

### Próximos puntos obligatorios antes de implementar

- Inspeccionar los accesores `MON_DATA_EXP` y `MON_DATA_LEVEL` para confirmar que leen/escriben el ancho de dato correcto tras pasar a 24 bits.
- Revisar la pantalla de resumen: el cálculo de experiencia restante usa `sum->level < MAX_LEVEL` y puede indexar `level + 1`; el nivel máximo debe ser el límite del jugador y el nivel 250 debe mostrar barra completa/cero restante.
- Revisar el límite de movimientos aprendidos y evolución por nivel: los learnsets de la base pueden contener niveles superiores a 100, y los algoritmos que recorren niveles deben tolerar 250 sin desbordamientos.
- Auditar el paquete de batalla e intercambio antes de afirmar compatibilidad entre dos copias del hack.
- Mantener `MAX_LEVEL = 100` como límite de datos de contenido original y crear un nombre separado para el límite del jugador. Los datos de entrenadores y encuentros salvajes no deben regenerarse ni modificarse.

## Tercera pasada: topes por medallas y puntos de entrada de EXP

Se inspeccionó también `src/caps.c` y los accesos de experiencia encontrados por búsqueda de símbolos:

- `GetCurrentLevelCap()` devuelve actualmente los topes por medallas (15, 19, 24, 29, 31, 33, 42, 46 y 58) y, al terminar la lista o no usar el sistema de topes, devuelve `MAX_LEVEL`. Para cumplir el diseño, el retorno final debe pasar a `MAX_PLAYER_LEVEL`, pero las entradas por medalla deben permanecer intactas.
- `TryIncrementMonLevel()` ya consulta `GetCurrentLevelCap()`; por ello, el cambio del retorno final permite alcanzar 250 después del último hito, siempre que su recorte de EXP y el tamaño de tabla también se amplíen.
- `GetSoftLevelCapExpValue()` escala la experiencia según la diferencia respecto al tope actual. Debe conservarse: no sustituir el sistema de topes blandos por un aumento global que afecte la progresión de la historia.
- El acceso de `MON_DATA_EXP` en `src/pokemon.c` lee/escribe el campo `experience` de `PokemonSubstruct0`. Al ampliar ese campo a 24 bits, debe comprobarse el tipo temporal usado por los setters y que el checksum siga cubriendo el mismo tamaño de substruct.
- `src/battle_interface.c` indexa la tabla con el nivel actual para dibujar la barra de EXP. Con una tabla hasta 250 puede seguir funcionando, pero necesita una condición explícita para el nivel máximo para no consultar un siguiente nivel inexistente.
- `src/pokemon_summary_screen.c` tiene una condición `sum->level < MAX_LEVEL` antes de consultar `level + 1`; debe cambiar al límite de jugador.
- `src/daycare.c` usa `MAX_LEVEL` como límite de iteraciones y como referencia al calcular el nivel después de pasos. Ambos usos necesitan una revisión específica.

La auditoría confirma que los límites por medallas existentes son reutilizables. El cambio correcto no es elevar el límite de todos los Pokémon: es mantener la tabla de medallas y cambiar únicamente el tope final del jugador a 250, mientras las rutinas de generación de NPC y salvajes siguen usando el máximo original.

## Cuarta pasada: ganancia de EXP durante el combate y utilidades

La búsqueda de referencias a `MAX_LEVEL` detectó un punto funcional adicional que no bastaba con corregir en las tablas: `PlayerHandleExpUpdate` en `src/battle_controller_player.c` finaliza la actualización de experiencia cuando el Pokémon del jugador alcanza `MAX_LEVEL`. Si no se cambia a `MAX_PLAYER_LEVEL`, un Pokémon de nivel 100 no podría seguir recibiendo experiencia en combate aunque las tablas y el almacenamiento admitieran 250.

También se identificaron usos con intención distinta:
- `src/move_relearner.c` usa `MAX_LEVEL` como nivel de referencia cuando está activada la opción de enseñar todos los movimientos de nivel. El aplicador propuesto lo eleva al máximo del jugador.
- `src/debug.c` limita a 100 el nivel seleccionable al crear Pokémon desde el menú de depuración; se propone elevar ese selector a 250.
- `test/test_runner_battle.c` rechaza niveles superiores a 100 al configurar escenarios automatizados; se propone permitir hasta 250 para probar esta modificación.
- Los límites de Battle Frontier y los datos de generación de Pokémon salvajes deben permanecer con su semántica original; no se cambiarán indiscriminadamente.

El aplicador de cambios base se amplió para incluir estos casos. Se verificó que cada fragmento de reemplazo añadido aparece exactamente una vez en la revisión upstream auditada. Esta comprobación de coincidencias no equivale a ejecutar el script sobre el árbol completo ni a compilar el código.
