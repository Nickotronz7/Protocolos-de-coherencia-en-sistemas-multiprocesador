# Interfaz (moesi/tkinterGUI.py)

`Application` (tk.Frame) se divide en: panel de control (modo, botones, instrucción manual, check maestro), panel de instrucciones por CPU, memoria y 4 cachés.

## Modos (`appMode`)

| Valor | Modo |
|---|---|
| 0 | Continuo (Start/Pause/Continue/Stop/Reset) |
| 1 | Paso a paso (*Next*: ejecuta una instrucción en las 4 CPUs) |
| 2 | N ciclos (spinbox `ciclosSpin`) |

Instrucción manual: elegir procesador, tipo (CALC/READ/WRITE), dirección y dato, botón *Do it*.

Reset reinicia el sistema y borra el historial de instrucciones de las cuatro CPUs.

Cada instrucción `CALC` tarda 0,1 segundos. Una escritura en memoria principal
(*write-back*) tarda 1 segundo; las escrituras que solo modifican la caché y las
lecturas de memoria no tienen esa espera. La interfaz sigue respondiendo durante
la pausa.

`checkMaster` habilita el bucle principal `programMainLoop`, que corre en un hilo aparte.

Dibujo: `drawMem`, `drawInst`, `drawInitCache`, `drawUpdateCacheAll`.
