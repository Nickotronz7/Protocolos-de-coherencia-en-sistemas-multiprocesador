# Protocolos de coherencia en sistemas multiprocesador

Simulador didáctico en Python (Tkinter) de un sistema multiprocesador de 4 CPUs con caché privada, bus compartido y memoria principal, que implementa el protocolo de coherencia **MOESI** con *snooping*.

## Ejecutar

Se necesita Python 3.8 o posterior. Tkinter, usado por la interfaz, debe estar
incluido en la instalación de Python; no se instala con `pip`. Comprueba que
está disponible ejecutando `python -m tkinter` (en macOS/Linux) o
`py -m tkinter` (en Windows); debe abrirse una ventana de prueba en una sesión
gráfica. Si aparece un error de `_tkinter`, instala o selecciona una
distribución de Python con soporte Tcl/Tk (en Linux puede requerir el paquete
Tkinter de la distribución) y crea de nuevo el entorno virtual con ese Python.

Desde la raíz del proyecto, crea y activa un entorno virtual, e instala las
dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En Windows PowerShell, usa en su lugar:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Con el entorno virtual activo, inicia la interfaz:

```bash
python main.py
```

Para ejecutar los tests del protocolo (no necesitan Tkinter ni NumPy):

```bash
python -m unittest discover -s tests -v
```

Para probar Reset y los write-backs en la interfaz (requiere NumPy, Tkinter y una sesión gráfica):

```bash
python -m unittest discover -s gui_tests -v
```

Al terminar, puedes salir del entorno virtual con `deactivate`. La carpeta
`.venv/` es local y está excluida de Git; vuelve a crearla siguiendo estos
pasos en cada equipo.

## Estructura

- `main.py`: punto de entrada de la aplicación.
- `moesi/`: componentes del simulador y su interfaz gráfica.
- `tests/`: pruebas del protocolo.
- `gui_tests/`: pruebas de la interfaz gráfica.
- `docs/`: documentación técnica del proyecto.

## Qué hace

- 4 procesadores (P1–P4), cada uno con su caché y su controlador de caché.
- Cada CPU genera instrucciones aleatorias: `CALC`, `READ <dir>` y `WRITE <dir> <dato>`.
  - Tipo de instrucción: normal(50, 10)/100 → `READ` < 0.40, `CALC` 0.40–0.60, `WRITE` ≥ 0.60.
  - Dirección: Poisson(λ=9) en binario de 4 bits. Dato: hexadecimal de 16 bits.
- La GUI muestra la instrucción actual de cada CPU, el estado/dirección/dato de cada línea de caché (M, O, E, S, I) y el contenido de la memoria.
- Modos de ejecución: continuo, paso a paso (botón *Next*), N ciclos, e instrucciones manuales para un procesador concreto.
- `CALC` tarda 0,1 segundos; cada escritura en memoria principal (*write-back*) tarda 1 segundo. Una escritura que solo actualiza la caché no espera a la memoria.

## Documentación

| Archivo | Contenido |
|---|---|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Módulos, clases y flujo de una instrucción |
| [MOESI.md](docs/MOESI.md) | Cómo se implementa el protocolo y tabla de transiciones |
| [GUI.md](docs/GUI.md) | Interfaz, modos y botones |
| [KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) | Bugs y deuda técnica detectados |
| [CLAUDE.md](CLAUDE.md) | Guía para trabajar en el repo con Claude Code |
| [requirements.txt](requirements.txt) | Dependencias instalables con pip |

## Licencia

Ver [LICENSE](LICENSE).
