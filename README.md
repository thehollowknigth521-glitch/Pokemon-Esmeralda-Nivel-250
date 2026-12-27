# Pokémon Esmeralda — límite de nivel 250

Proyecto experimental para desarrollar un parche de Pokémon Esmeralda (edición española) que permita a los Pokémon del jugador alcanzar el nivel 250.

> **Estado: planificación inicial.** Este repositorio todavía no contiene un parche jugable ni código de modificación. La compatibilidad con la ROM española debe verificarse antes de implementar cambios.

## Objetivos

- Permitir que los Pokémon del jugador alcancen niveles del 1 al 250.
- Mantener sin cambios los niveles de Pokémon salvajes y de los entrenadores NPC.
- Permitir combates entre jugadores humanos con Pokémon por encima del nivel 100.
- A partir del nivel 100, mantener constante el requisito de experiencia por nivel: cada subida de nivel de 100→101 hasta 249→250 requerirá la misma experiencia que 99→100.
- No redistribuir la ROM original. El resultado publicable será un parche que cada usuario aplicará a su propia copia legal.

## ROM de referencia

La ROM aportada para orientar el proyecto se identificó como:

- Archivo: `Pokemon - Edicion Esmeralda (Spain).gba`
- Tamaño: 16 MiB
- SHA-1: `fe1558a3dcb0360ab558969e09b690888b846dd9`
- MD5: `67b770405f7b87589e0342513b25fe9b`

Estos hashes identifican el archivo de referencia, pero **no demuestran todavía que el proyecto de descompilación elegido sea compatible**. No se incluye la ROM en este repositorio.

## Plan técnico

1. Identificar una base de código que corresponda exactamente a la edición española o establecer una conversión reproducible y verificable.
2. Auditar los límites de nivel y las rutinas de experiencia, estadísticas, evolución, interfaz y datos de combate.
3. Implementar el límite 250 para Pokémon del jugador sin alterar los equipos ni los niveles de los entrenadores NPC ni los encuentros salvajes.
4. Revisar por separado los combates entre jugadores y las rutinas de cálculo de nivel/estadísticas.
5. Compilar y probar una ROM modificada localmente.
6. Generar un parche BPS y documentar cómo aplicarlo a la ROM de referencia.

## Criterios de aceptación

- Un Pokémon del jugador puede subir hasta nivel 250 y no superar ese límite.
- Cada subida entre 100 y 250 exige la misma cantidad de experiencia que la subida 99→100.
- Los Pokémon salvajes y los equipos/niveles de los entrenadores NPC conservan el comportamiento original.
- Los combates entre jugadores gestionan correctamente niveles superiores a 100.
- El parche se aplica únicamente a la ROM base verificada y se comprueba el resultado mediante hashes y pruebas de juego.

## Compilación y uso

Todavía no hay instrucciones de compilación ni un archivo de parche: se añadirán cuando se haya confirmado la base compatible y exista una implementación comprobable.

## Aviso

Pokémon y sus marcas pertenecen a sus respectivos titulares. Este proyecto es una modificación no oficial, sin afiliación ni respaldo de Nintendo, Game Freak o The Pokémon Company. No alojes ni compartas ROMs con copyright en este repositorio.
