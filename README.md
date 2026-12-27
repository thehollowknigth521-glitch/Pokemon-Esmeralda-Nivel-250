# Pokémon Esmeralda — límite de nivel 250

Proyecto experimental para desarrollar un parche de Pokémon Esmeralda (edición española) que permita a los Pokémon del jugador alcanzar el nivel 250.

> **Estado: diseño técnico documentado; implementación pendiente.** Todavía no hay una ROM modificada compilada ni un parche BPS.

## Objetivos

- Permitir que los Pokémon del jugador alcancen niveles del 1 al 250.
- Mantener sin cambios los niveles de Pokémon salvajes y de los entrenadores NPC.
- Permitir combates entre jugadores humanos con Pokémon por encima del nivel 100.
- A partir del nivel 100, mantener constante el requisito de experiencia por nivel: cada subida de nivel de 100→101 hasta 249→250 requerirá la misma experiencia que 99→100.
- Requerir partida nueva; no se garantiza compatibilidad con partidas antiguas.
- No redistribuir la ROM original. El resultado publicable será un parche que cada usuario aplicará a su propia copia legal.

## ROM y base de código verificadas

La ROM aportada para orientar el proyecto se identificó como:

- Archivo: `Pokemon - Edicion Esmeralda (Spain).gba`
- Tamaño: 16 MiB
- SHA-1: `fe1558a3dcb0360ab558969e09b690888b846dd9`
- MD5: `67b770405f7b87589e0342513b25fe9b`

La base de descompilación [Pokeemerald-Base-Hispana](https://github.com/ivaantxo/Pokeemerald-Base-Hispana) publica el mismo SHA-1 en su archivo `rom.sha1`; por tanto, es la base de referencia elegida. El commit auditado es `74c8121ffd01a27b349975693e18537dade38b34`.

No se incluye la ROM en este repositorio.

## Diseño técnico

Consulta [el diseño de implementación del nivel 250](docs/diseno-implementacion-nivel-250.md) y [la auditoría técnica inicial](docs/auditoria-tecnica-inicial.md).

La estrategia es conservar `MAX_LEVEL = 100` para la generación de contenido NPC/salvaje y añadir un límite separado para la progresión del jugador. Los límites por medallas existentes se mantienen durante la aventura; tras el último hito, el jugador podrá llegar a 250.

## Criterios de aceptación

- Un Pokémon del jugador puede subir hasta nivel 250 y no superar ese límite.
- Cada subida entre 100 y 250 exige la misma cantidad de experiencia que la subida 99→100 de su curva.
- Los Pokémon salvajes y los equipos/niveles de los entrenadores NPC conservan el comportamiento original.
- Los combates entre jugadores gestionan correctamente niveles superiores a 100.
- El parche se aplica únicamente a la ROM base verificada y se comprueba el resultado mediante hashes y pruebas de juego.

## Próximos pasos

1. Implementar el nuevo campo de experiencia de 24 bits y las seis curvas ampliadas.
2. Adaptar el cálculo de nivel, los límites por medallas, caramelos raros y guardería.
3. Revisar las barras de experiencia, la pantalla de datos, estadísticas, evolución y aprendizaje de movimientos.
4. Auditar y probar los protocolos de combate e intercambio entre jugadores.
5. Compilar y probar la ROM modificada localmente.
6. Generar un parche BPS y documentar cómo aplicarlo.

## Aviso

Pokémon y sus marcas pertenecen a sus respectivos titulares. Este proyecto es una modificación no oficial, sin afiliación ni respaldo de Nintendo, Game Freak o The Pokémon Company. No alojes ni compartas ROMs con copyright en este repositorio.
