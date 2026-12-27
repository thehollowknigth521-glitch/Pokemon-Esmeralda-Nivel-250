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


## Quinta pasada: empaquetado, guardados e intercambio/combate por cable

Se revisaron `include/pokemon.h`, `src/pokemon.c`, `src/trade.c`, `src/link.c` y las rutinas de transferencia de equipos del motor de batalla, en el commit upstream `74c8121ffd01a27b349975693e18537dade38b34`.

### Resultados confirmados

1. **El tamaño del bloque seguro puede conservarse.** `PokemonSubstruct0` distribuye actualmente 32 bits entre `experience:21`, `nickname11:8` y `unused_04:3`. Al redefinirlo como `experience:24` seguido de `nickname11:8`, el total sigue siendo 32 bits. Esto conserva el tamaño de cada substruct y, por extensión, el tamaño de `BoxPokemon` y `Pokemon`, aunque cambia el significado/posición de los bits y hace incompatibles los guardados anteriores. Se mantiene el requisito de partida nueva.
2. **Checksum y cifrado recorren el bloque seguro completo.** Las rutinas de checksum, cifrado y descifrado iteran sobre `boxMon->secure.raw` usando `ARRAY_COUNT`. Si el tamaño de los substructs se conserva, esas rutinas siguen cubriendo el mismo número de palabras; aun así, debe probarse en ROM que escribir, guardar, apagar, cargar y volver a editar un Pokémon con más de 21 bits de EXP conserva el valor y el checksum.
3. **Los accesores usan un tipo de 32 bits.** `MON_DATA_EXP` devuelve el campo como valor de datos y el setter usa `SET32`. Un campo de 24 bits cabe en esa ruta. La prueba debe incluir valores superiores a `0x1FFFFF` (el máximo de 21 bits) y el máximo de la curva fluctuante al nivel 250 (`11.857.400`).
4. **Intercambio: los equipos se envían como bytes de `struct Pokemon`.** `src/trade.c` copia bloques de dos Pokémon con `sizeof(struct Pokemon) * 2`. Por tanto, conservar el tamaño de `struct Pokemon` evita desplazar el tamaño de los bloques de intercambio dentro de esta misma versión modificada. No implica compatibilidad con una ROM sin modificar: el significado del campo de experiencia será distinto y no se debe intercambiar entre builds diferentes.
5. **Combate por cable: se transmiten equipos y Pokémon de batalla por bloques.** `src/link.c` y el código de batalla usan `sizeof(struct Pokemon)`/`sizeof(struct BattlePokemon)` para transferir estructuras. `BattlePokemon.level` es `u8` y `BattlePokemon.experience` es `u32`; ambos anchos pueden representar los niveles/EXP previstos. Aun así, las rutinas de carga de datos, el nivel enviado y la lógica de sincronización deben probarse en una batalla entre dos consolas/emuladores que ejecuten exactamente el mismo hack.
6. **`metLevel` no es el nivel actual.** Se almacena como `u16 metLevel:7` y se copia al dato de procedencia del Pokémon. No es el campo `level` del equipo ni `BattlePokemon.level`. Se mantiene en 7 bits para no cambiar el formato de procedencia: la implementación no debe escribir ahí el nivel actual al subirlo ni al intercambiarlo. Un Pokémon capturado originalmente a nivel 100 seguirá teniendo `metLevel = 100` aunque después alcance 250.

### Correcciones y cautelas

- La frase de la primera sección que indicaba que los 3 bits reservados no eran contiguos a `experience` es incorrecta: los campos aparecen consecutivamente dentro del mismo grupo de bits y la suma es 21 + 8 + 3 = 32. La redistribución a 24 + 8 es viable en tamaño, pendiente de confirmar con el compilador objetivo y pruebas.
- No se debe prometer compatibilidad de intercambio/combate con el juego oficial ni con builds anteriores. La garantía objetivo es entre copias del mismo hack y de la misma versión.
- No se ha verificado todavía una sesión real de intercambio o combate multijugador; la inspección del código solo confirma los anchos y los tamaños de transferencia utilizados.

### Pruebas nuevas obligatorias

- Crear un Pokémon de cada curva con EXP por encima de `0x1FFFFF`, guardar y recargar varias veces y comprobar `MON_DATA_EXP`, nivel y checksum.
- Probar Pokémon de nivel 100, 101, 127, 128, 249 y 250 en resumen, combate y guardado. El caso 128 debe comprobar que `metLevel` permanece como procedencia original y no se trunca/modifica al cambiar el nivel actual.
- Intercambiar equipos que incluyan Pokémon por encima del nivel 100 entre dos instancias del mismo build; comprobar nivel, EXP, movimientos, objeto, OT y checksum tras el intercambio.
- Iniciar combate link con Pokémon por encima del nivel 100 y verificar que ambas partes muestran y calculan el mismo nivel y estadísticas.
- Comprobar explícitamente que entrenadores NPC y encuentros salvajes conservan sus niveles originales, tanto en combate normal como en link.



## Sexta pasada: límites terminales de EXP y caramelos

La inspección de funciones completas ha descubierto tres casos que no estaban cubiertos por la primera versión de `apply_level250_core.py`:

1. `src/battle_interface.c` calculaba la experiencia del siguiente nivel con `table[level + 1]` al actualizar la caja de estado. Para nivel 250 eso consulta el índice 251. El aplicador ya contiene una rama que asigna una barra vacía/completa sin consultar el siguiente índice cuando `level == MAX_PLAYER_LEVEL`.
2. `Task_GiveExpToMon` en `src/battle_controller_player.c` también consultaba `level + 1` para Pokémon del equipo que reciben EXP sin usar la barra. El control de `PlayerHandleExpUpdate` solo protege al Pokémon activo; no basta para un compañero o Pokémon de reserva que ya esté en nivel 250. El aplicador se ha ampliado para terminar la tarea sin añadir EXP al alcanzar el máximo.
3. El bloque de Caramelo Raro/Caramelo EXP de `src/pokemon.c` aún usaba `MAX_LEVEL` para bloquear caramelos en 100 y para saturar la experiencia de caramelos EXP. El aplicador se ha ampliado para usar `MAX_PLAYER_LEVEL` en esas dos condiciones.

El cambio del aplicador se ha registrado en el commit `c1ba9512d0a4fd0b33c01f20d5272e2bff7cfbfb`. Se revisó el fragmento añadido para confirmar que los saltos de línea se representan correctamente en las cadenas de sustitución.

**Pendiente de validación ejecutable:** aunque se han comprobado visualmente los fragmentos contra la revisión upstream, aún no se ha ejecutado el script en un árbol fuente completo. La siguiente prueba debe confirmar que cada sustitución encuentra exactamente el número esperado de coincidencias y que la compilación no produce errores.


## Séptima pasada: usos restantes de `MAX_LEVEL` y aislamiento del contenido original

Se consultaron las referencias de `MAX_LEVEL` en el commit PBH auditado. No todas deben convertirse en `MAX_PLAYER_LEVEL`; hacerlo indiscriminadamente alteraría contenido que debe conservar sus límites originales.

### Referencias que deben permanecer en 100

- `src/dexnav.c`: limita la bonificación de nivel de los encuentros DexNav. Es generación de Pokémon salvajes y debe seguir limitada a 100.
- `include/constants/battle_frontier.h` y los cálculos de modos abiertos de la Frontera: representan las reglas originales de esos formatos, no el límite de entrenamiento del equipo del jugador.
- `src/party_menu.c`: el límite para los modos de instalación/facilidad que devuelven `MAX_LEVEL` forma parte de sus reglas de entrada; no debe elevarse automáticamente.
- Los valores `max_level` predeterminados del generador de encuentros salvajes permanecen en 100.
- `MAX_LEVEL` en la aserción de `metLevel` conserva el límite de 7 bits del nivel de procedencia. No es el nivel actual del Pokémon.

### Referencias de jugador que sí requieren nivel 250

- Cálculo del nivel a partir de EXP, saturación de EXP, Caramelo Raro/EXP, guardería, resumen, barra de EXP, reparto de EXP, selector de depuración, re-aprendizaje y tope final tras medallas: el aplicador los cambia a `MAX_PLAYER_LEVEL`.
- Las condiciones de nivel máximo en la interfaz de batalla deben permitir progreso hasta 250, pero no leer la entrada 251.

### Conclusión de esta pasada

El límite global `MAX_LEVEL` se conserva deliberadamente en 100 para que los sistemas de contenido original sigan acotados. `MAX_PLAYER_LEVEL` es el límite de progresión del equipo del jugador. Esta separación es el mecanismo principal para no subir accidentalmente los niveles de NPC, salvajes ni formatos competitivos con reglas propias.

### Estado de la validación automatizada

Se añadió `.github/workflows/validate-level250.yml` tanto a `dev/nivel-250` como a `main`. El workflow instala las dependencias Linux, valida la sintaxis Python, ejecuta las pruebas matemáticas, aplica los dos scripts sobre la revisión PBH fijada y ejecuta `make -j2`. No publica la ROM como artefacto.

La API no muestra ejecuciones asociadas a los commits que añadieron el workflow. Las escrituras hechas mediante la integración de GitHub no inician automáticamente workflows; el primer lanzamiento debe hacerse desde la pestaña **Actions** de GitHub mediante **Run workflow**, seleccionando la rama `main`. Hasta que esa ejecución termine, no hay resultado de compilación que se pueda declarar.
