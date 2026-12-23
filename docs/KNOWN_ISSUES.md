# Problemas conocidos

Detectados leyendo el código. Ordenados por impacto.

## Abiertos

- **Tests parciales.** `tests/test_moesi.py` cubre el protocolo y `gui_tests/test_reset.py` comprueba Reset y write-backs en la interfaz; faltan pruebas de generación de instrucciones (`moesi/cpu.py`) y del resto de la GUI. Probar a mano: modo continuo, paso a paso, N ciclos e instrucción manual.

## Resueltos

### Correctitud del protocolo
1. ~~Invalidación sin comprobar tag~~ → `CONTROLLER.invalidate` solo invalida si la línea contiene esa dirección.
2. ~~`write` hit en I~~ → una línea I con la misma etiqueta se trata como fallo de escritura (se instala en M sin acceder al bus, porque la celda se escribe entera).
3. ~~`wirte_EC` redundante~~ → eliminado; `read` ahora tiene una sola ruta de fallo que hace write-back solo si el desalojo es de M u O.
4. ~~`readMiss_Alert` sobreescribe controladores~~ → cada estado guarda una lista y se actualizan todos los poseedores.

### Hilos / modo continuo
5. ~~`Thread(target=f())` ejecutaba `f()` en el hilo principal~~ → `Thread(target=f, args=...)`. Las CPUs de cada ciclo se ejecutan en paralelo y el ciclo espera a todas. Un `RLock` en `BUS` (`bus.lock`) serializa las transacciones de caché.
6. ~~Bucle infinito en modo 0 (`n = 100`) y typo `self.running`~~ → `programMainLoop` es un único hilo de fondo que ejecuta ciclos mientras `runnig` esté activo; sin `self.running`.
7. ~~`checkMaster_Clicked` reemplazaba el `BooleanVar`~~ → se lee con `.get()`. Lo mismo en `checkBox_clicked`.
8. ~~Tkinter desde hilos secundarios~~ → los dibujos se encolan (`ui_safe` / `run_on_ui`) y los ejecuta el hilo principal con `after`.

### Generación de instrucciones
9. ~~`genMemDir` podía devolver 16~~ → acotado a 15 (`0000`–`1111`).
10. ~~`genInst` podía salir de [0,1]~~ → valor recortado a [0,1]; los negativos ya no caen en WRITE. Además, `genDato` genera siempre 4 dígitos hexadecimales (antes podía generar 1 o 2).

### Otros
11. ~~Falta `.gitignore` y `__pycache__/*.pyc` versionado~~ → `.gitignore` excluye `__pycache__/` y `*.pyc`, y los archivos ya no están rastreados por git.
12. ~~`.vscode/settings.json` con ruta de Windows~~ → eliminada la ruta.
13. ~~Lógica duplicada en `compute`/`continuosCompute`/`manualCompute`~~ → todas usan `CPU._execute`.
14. ~~`CACHE_BLOCK(i+j)` con ids duplicados~~ → `CACHE_BLOCK(i*2+j)`, ids 0–3.
15. ~~Sin tests~~ → ver *Abiertos*: hay tests del protocolo y de Reset, pero la cobertura sigue siendo parcial.
16. ~~Reset conservaba el historial de instrucciones~~ → limpia los cuatro paneles y descarta instrucciones pendientes de las CPUs anteriores.
17. ~~El write-back al leer una copia en O no actualizaba la memoria en la GUI~~ → el controlador informa del write-back para que la CPU solicite el redibujo.
