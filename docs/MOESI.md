# Protocolo MOESI en este proyecto

Estados: **M**odified, **O**wned, **E**xclusive, **S**hared, **I**nvalid.

## Lectura (`CONTROLLER.read`)

- Acierto con estado ≠ I: devuelve el dato local.
- Acierto en I o fallo: `BUS.readMiss_Alert(dir)` hace snoop en todos los controladores (`controllerGet` devuelve `[estado, dato, controlador]` si tienen la línea válida) con esta prioridad:

| Otro caché tiene | Acción del bus | Estado del solicitante | Estado del otro |
|---|---|---|---|
| E | Da el dato | S | E → S |
| O | Da el dato y hace write-back a memoria | S | O (sin cambio) |
| M | Da el dato | S | M → O |
| Nadie | Lee de memoria | E | – |

- Si la línea que se reemplaza está en M u O, se hace write-back antes.

## Escritura (`CONTROLLER.write`)

- Acierto: escribe, `invalidateAlert` a todos, estado → M.
- Fallo con línea previa en I/S: instala, invalida, → M.
- Fallo con línea previa en M/O/E: write-back de la línea desalojada, instala, invalida, → M.

## Retorno y GUI

Cuando `read`/`write` devuelve una **lista**, significa que hubo write-back,
incluso si ocurrió al leer una copia en O; `CPU` lo usa para redibujar la memoria.
