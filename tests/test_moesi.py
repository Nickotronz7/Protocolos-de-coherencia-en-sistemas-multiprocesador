"""Tests del protocolo MOESI (sin GUI, sin numpy).

Ejecutar desde la raíz del proyecto:
    python3 -m unittest discover -s tests -v
"""
import os
import random
import sys
import unittest

# Permite importar los módulos del proyecto desde la carpeta tests/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from moesi.bus import BUS          # noqa: E402
from moesi.cache import CACHE      # noqa: E402
from moesi.controller import CONTROLLER  # noqa: E402
from moesi.mem import MEMORY       # noqa: E402


# Mock: MEMORY.wall() imprime en cada acceso; en los tests no lo queremos.
MEMORY.wall = lambda self: None


def crear_sistema(n_cpus=4):
    """Monta N cachés + bus + memoria, igual que init_Compu() de la GUI."""
    mem = MEMORY(1)
    bus = BUS(mem)
    ctrls = [CONTROLLER(CACHE(), bus) for _ in range(n_cpus)]
    return mem, bus, ctrls


def estado(ctrl, ledir):
    """Estado MOESI de la línea de 'ctrl' que corresponde a 'ledir' (I si es otra dirección)."""
    c = ctrl.cache
    if c.get_ledir(ledir) != ledir:
        return 'I'
    return c.get_EC(ledir)


class TestLectura(unittest.TestCase):

    def test_lectura_sin_copias_da_E_desde_memoria(self):
        mem, bus, (c1, c2, c3, c4) = crear_sistema()
        self.assertEqual(c1.read('0001'), '0000')
        self.assertEqual(estado(c1, '0001'), 'E')

    def test_lectura_con_E_remota_pasa_ambas_a_S(self):
        mem, bus, (c1, c2, c3, c4) = crear_sistema()
        c1.read('0001')              # c1: E
        self.assertEqual(c2.read('0001'), '0000')
        self.assertEqual(estado(c1, '0001'), 'S')
        self.assertEqual(estado(c2, '0001'), 'S')

    def test_lectura_con_M_remota_da_dato_y_pasa_a_O(self):
        mem, bus, (c1, c2, c3, c4) = crear_sistema()
        c1.write('1010', 'ABCD')     # c1: M con dato nuevo
        self.assertEqual(c2.read('1010'), 'ABCD')
        self.assertEqual(estado(c1, '1010'), 'O')   # el dueño pasa a O
        self.assertEqual(estado(c2, '1010'), 'S')
        # Memoria aún no tiene el dato: la línea O no se escribe hasta desalojarse
        self.assertEqual(mem.readData('1010'), '0000')

    def test_lectura_con_O_remota_hace_write_back(self):
        mem, bus, (c1, c2, c3, c4) = crear_sistema()
        c1.write('1010', 'ABCD')
        c2.read('1010')              # c1 queda en O
        c3.read('1010')              # c3 debe recibir el dato de O...
        self.assertEqual(mem.readData('1010'), 'ABCD')  # ...y memoria se actualiza
        self.assertEqual(estado(c1, '1010'), 'O')


class TestEscritura(unittest.TestCase):

    def test_escritura_invalida_copias_compartidas(self):
        mem, bus, (c1, c2, c3, c4) = crear_sistema()
        c1.read('0001')
        c2.read('0001')              # ambas en S
        c3.write('0001', 'BEEF')
        self.assertEqual(estado(c1, '0001'), 'I')
        self.assertEqual(estado(c2, '0001'), 'I')
        self.assertEqual(estado(c3, '0001'), 'M')

    def test_escritura_sobre_I_con_misma_etiqueta_se_trata_como_fallo(self):
        # Caso de KNOWN_ISSUES #2: write sobre línea I no debe quedar como acierto
        mem, bus, (c1, c2, c3, c4) = crear_sistema()
        c1.read('0000')              # c1: E
        c2.write('0000', 'AAAA')     # c1 pasa a I
        self.assertEqual(estado(c1, '0000'), 'I')
        self.assertEqual(c1.write('0000', 'BBBB'), 'BBBB')
        self.assertEqual(estado(c1, '0000'), 'M')
        self.assertEqual(estado(c2, '0000'), 'I')

    def test_desalojo_de_M_hace_write_back_y_devuelve_lista(self):
        mem, bus, (c1, c2, c3, c4) = crear_sistema()
        c1.write('0000', 'AAAA')     # c1: M
        # 1010 cae en el mismo índice (bits 1 y 3 iguales) y reemplaza a 0000
        r = c1.write('1010', 'BBBB')
        self.assertIsInstance(r, list)           # contrato: lista = hubo write-back
        self.assertEqual(mem.readData('0000'), 'AAAA')


class TestInvalidacion(unittest.TestCase):

    def test_invalidar_no_descarta_otra_direccion_modificada(self):
        # Caso de KNOWN_ISSUES #1: c2 escribe 1010 y NO debe borrar la M de 0000
        mem, bus, (c1, c2, c3, c4) = crear_sistema()
        c1.write('0000', 'AAAA')     # c1: M con 0000
        c2.write('1010', 'BBBB')     # misma línea física en c1 pero otra etiqueta
        self.assertEqual(estado(c1, '0000'), 'M')
        self.assertEqual(c1.read('0000'), 'AAAA')  # el dato no se perdió


class TestPropiedades(unittest.TestCase):
    """Tests de propiedades: se generan operaciones aleatorias y se comprueba
    que el sistema siempre cumple las reglas, no solo casos fijos."""

    def test_secuencia_aleatoria_respeta_coherencia(self):
        rng = random.Random(1234)  # semilla fija: el test es reproducible
        mem, bus, ctrls = crear_sistema()
        modelo = {}                # valor "correcto" de cada dirección
        direcciones = ['{:04b}'.format(i) for i in range(16)]

        for _ in range(3000):
            cpu = rng.randrange(4)
            ledir = rng.choice(direcciones)
            if rng.random() < 0.5:
                dato = '{:04X}'.format(rng.randrange(65536))
                ctrls[cpu].write(ledir, dato)
                modelo[ledir] = dato
            else:
                valor = ctrls[cpu].read(ledir)
                if isinstance(valor, list):   # write-back: el valor real está en [0]
                    valor = valor[0]
                # Lectura debe devolver lo último escrito (o 0000 si nunca se escribió)
                self.assertEqual(valor, modelo.get(ledir, '0000'))

            # Invariante: a lo sumo un dueño (M/O/E) por dirección, y M es exclusiva
            for d in direcciones:
                estados = [estado(c, d) for c in ctrls]
                duenos = [e for e in estados if e in ('M', 'O', 'E')]
                self.assertLessEqual(len(duenos), 1, 'varios dueños para ' + d)
                if 'M' in estados:
                    self.assertEqual(estados.count('M'), 1)
                    self.assertTrue(all(e in ('M', 'I') for e in estados),
                                    'M no es exclusiva en ' + d)


if __name__ == '__main__':
    unittest.main()
