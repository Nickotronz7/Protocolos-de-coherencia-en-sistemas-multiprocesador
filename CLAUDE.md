# CLAUDE.md

Simulador MOESI de 4 CPUs en Python + Tkinter. Lee [ARCHITECTURE.md](docs/ARCHITECTURE.md), [MOESI.md](docs/MOESI.md) y [KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) antes de cambiar la lógica.

## Comandos
- Preparar entorno: `python3 -m venv .venv && source .venv/bin/activate && python -m pip install -r requirements.txt`
- Ejecutar: `python main.py` (necesita Tkinter disponible en la instalación de Python)
- No hay linter ni tests automáticos configurados.

## Reglas
- **No añadir a Claude como coautor en los commits** (sin línea `Co-Authored-By`).
- Idioma de documentación y mensajes de commit: español.
- No hacer commit ni push salvo que se pida.
- Direcciones son strings binarios de 4 bits; no convertir a int sin actualizar `moesi/cache.py` y `moesi/mem.py`.
- Un valor de retorno tipo lista de `controller.read/write` significa "hubo write-back" (la CPU lo usa para redibujar memoria); mantener ese contrato.
- Mantener `docs/KNOWN_ISSUES.md` al día al corregir algo.
