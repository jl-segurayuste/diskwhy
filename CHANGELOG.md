# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones según
[SemVer](https://semver.org/lang/es/). Cada versión publicada tiene su etiqueta `vX.Y.Z` y su
release en GitHub; desde la 0.1.7, también su paquete en PyPI. Las versiones anteriores a la
0.1.5 no tienen etiqueta: se publicaron solo en la rama principal.

## [0.2.0] — 2026-12-22

### Seguridad
- Analizar una carpeta ajena con un repo de git podía ejecutar un programa elegido en su
  `.git/config` (`core.fsmonitor`). Ahora se anula.
- Los nombres y textos de ficheros ajenos se escapan al mostrarlos: podían llevar secuencias que
  borran líneas de la terminal y esconder un hallazgo.

### Añadido
- `--min-size` (p. ej. `--min-size 100MB`) oculta las carpetas pequeñas.
- El informe termina con el espacio recuperable total.

### Corregido
- `--only`/`--skip` con un check que no existe sale con código 2 en vez de «0 hallazgos».
- Un entorno virtual huérfano contaba dos veces en el total.

## [0.1.8] — 2026-12-10

### Corregido
- `scan` sale con código 2 y un mensaje claro por stderr si la ruta no existe o no es un
  directorio. Antes terminaba con código 0 y «0 hallazgos», así que un error al escribir la ruta
  pasaba en verde en un CI.

### Interno
- CI: comprobación de tipos con mypy y cobertura mínima en todos los jobs de tests.

## [0.1.7] — 2026-12-02

### Añadido
- Publicado en PyPI: `pipx install diskwhy` o `pip install diskwhy`.
- Política de seguridad (`SECURITY.md`) con aviso privado de vulnerabilidades.

### Interno
- Licencia declarada en formato SPDX y CI con Python 3.15.
- El CI mide la cobertura de tests (ramas incluidas) y exige un mínimo; permisos mínimos del token.

## [0.1.6] — 2026-11-30

### Añadido
- Opción `--version`.

## [0.1.5] — 2026-11-30

### Añadido
- Captura de la salida en el README.

### Corregido
- El título de un entorno huérfano ya no repite la ruta.

## 0.1.4 — 2026-11-04

### Cambiado
- Si un check no se puede ejecutar, la salida es 2 (análisis incompleto) en vez de pasar por verde.

## 0.1.3 — 2026-11-04

### Corregido
- El tamaño de las carpetas se mide como `du`: bloques realmente ocupados (ficheros dispersos) y
  cada inodo una sola vez (enlaces duros).

## 0.1.2 — 2026-11-04

### Corregido
- Los ficheros con nombres no ASCII (tildes, eñes) se saltaban en silencio: git escapaba la ruta.
  Ahora se usa `core.quotePath=false`.

## 0.1.1 — 2026-11-04

### Corregido
- `docker_reclaimable` trataba como cero los valores fraccionarios (`0.5GB`).
- `orphaned_envs` daba por huérfanos, con gravedad alta, venvs de proyectos que usan
  `requirements-dev.txt`, `requirements/`, `uv.lock`, `environment.yml` o solo scripts.
- `reclaimable_dirs` daba por seguro borrar `build/`, `dist/`, `target/`, `coverage/` y `.cache/`
  aunque tuvieran código versionado; si git tiene ficheros dentro, se tratan como código.

## 0.1.0 — 2026-07-26

### Añadido
- Primera versión: explica por qué una carpeta pesa tanto y qué es seguro borrar
  (`node_modules`, venvs y cachés regenerables, entornos virtuales huérfanos, lockfiles
  duplicados entre proyectos y espacio reclamable de Docker). Solo lectura: nunca borra nada ni
  ejecuta `docker system prune`.

[0.2.0]: https://github.com/jl-segurayuste/diskwhy/releases/tag/v0.2.0
[0.1.8]: https://github.com/jl-segurayuste/diskwhy/releases/tag/v0.1.8
[0.1.7]: https://github.com/jl-segurayuste/diskwhy/releases/tag/v0.1.7
[0.1.6]: https://github.com/jl-segurayuste/diskwhy/releases/tag/v0.1.6
[0.1.5]: https://github.com/jl-segurayuste/diskwhy/releases/tag/v0.1.5
