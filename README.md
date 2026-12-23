# Protocolos de coherencia en sistemas multiprocesador

Simulador didáctico en Python (Tkinter) de un sistema multiprocesador de 4 CPUs con caché privada, bus compartido y memoria principal, que implementa el protocolo de coherencia **MOESI** con *snooping*.

## Ejecutar

```bash
python3 main.py
```

Requisitos: Python 3.8+, `numpy`, `tkinter` (incluido con Python en la mayoría de instalaciones).

## Qué hace

- 4 procesadores (P1–P4), cada uno con su caché y su controlador de caché.
- Cada CPU genera instrucciones aleatorias: `CALC`, `READ <dir>` y `WRITE <dir> <dato>`.
  - Tipo de instrucción: normal(50, 10)/100 → `READ` < 0.40, `CALC` 0.40–0.60, `WRITE` ≥ 0.60.
  - Dirección: Poisson(λ=9) en binario de 4 bits. Dato: hexadecimal de 16 bits.
- La GUI muestra la instrucción actual de cada CPU, el estado/dirección/dato de cada línea de caché (M, O, E, S, I) y el contenido de la memoria.
- Modos de ejecución: continuo, paso a paso (botón *Next*), N ciclos, e instrucciones manuales para un procesador concreto.

## Documentación

| Archivo | Contenido |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Módulos, clases y flujo de una instrucción |
| [MOESI.md](MOESI.md) | Cómo se implementa el protocolo y tabla de transiciones |
| [GUI.md](GUI.md) | Interfaz, modos y botones |
| [KNOWN_ISSUES.md](KNOWN_ISSUES.md) | Bugs y deuda técnica detectados |
| [CLAUDE.md](CLAUDE.md) | Guía para trabajar en el repo con Claude Code |

## Licencia

Ver [LICENSE](LICENSE).
