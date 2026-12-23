# Arquitectura

```
CPU1..CPU4 ─► CONTROLLER ─► CACHE ─► CACHE_BLOCK
                  │
                  ▼
                 BUS ─► MEMORY
        (snoop a todos los CONTROLLER)
```

| Archivo | Clase | Responsabilidad |
|---|---|---|
| `main.py` | – | Crea `tk.Tk()` y lanza `Application` |
| `moesi/tkinterGUI.py` | `Application` | GUI, hilos, modos de ejecución, dibujo de memoria/cachés. Instancia todo el sistema en `init_Compu()` |
| `moesi/cpu.py` | `CPU` | Genera instrucciones (`genInst`, `genMemDir`, `genDato`) y las ejecuta contra su controlador: `compute` (un paso), `continuosCompute` (si el flag está activo), `manualCompute` |
| `moesi/controller.py` | `CONTROLLER` | Lógica MOESI de un procesador: `read`, `write`, `invalidate`, `controllerGet` (responde al snoop), `update_EC` |
| `moesi/cache.py` | `CACHE` | 2 conjuntos × 2 bloques (4 líneas). Índices: conjunto = último bit de la dirección, bloque = segundo bit |
| `moesi/cacheCell.py` | `CACHE_BLOCK` | Línea: `coer` (estado), `dir` (dirección completa usada como tag), `data` |
| `moesi/bus.py` | `BUS` | Mantiene el conjunto de controladores; `invalidateAlert`, `readMiss_Alert` (snoop de lectura), `WB` (write-back) |
| `moesi/mem.py` | `MEMORY` | 4 bloques × 4 celdas de 16 bits (hex). Dirección 4 bits: `[:2]` bloque, `[2:]` celda |

## Flujo de una instrucción

1. `CPU.genInst()` produce un texto como `P2: WRITE 1010 1F3A`.
2. `CPU` lo parsea y llama a `controller.read/write`.
3. El controlador consulta su caché; en fallo o transición de estado usa el bus (`readMiss_Alert`, `invalidateAlert`, `WB`).
4. La CPU lanza hilos que llaman a `gui.drawInst`, `gui.drawUpdateCacheAll` y, si el retorno es una lista (hubo write-back), `gui.drawMem`.

## Convenciones

- Direcciones: strings binarios de 4 caracteres (`'1010'`).
- Respuesta de `CACHE.getData`: `[estado, dato]` o `['ReadMiss']`.
- Nombres en inglés/español mezclados y con typos históricos (`wirte_EC`, `continuos`, `runnig`); no renombrar sin revisar todas las referencias.
