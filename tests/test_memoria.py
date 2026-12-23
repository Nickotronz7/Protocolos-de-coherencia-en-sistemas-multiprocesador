import time
import unittest
from unittest.mock import patch

from moesi.mem import MEMORY


class TestTiempoMemoria(unittest.TestCase):
    def test_writeback_espera_un_segundo_antes_de_actualizar_memoria(self):
        memoria = MEMORY(1)
        inicio = time.monotonic()
        memoria.writeData('1010', 'FFFF')
        duracion = time.monotonic() - inicio

        self.assertGreaterEqual(duracion, 1)
        self.assertEqual(memoria.readData('1010'), 'FFFF')

    def test_lectura_no_espera_y_escritura_actualiza_tras_pausa(self):
        memoria = MEMORY(1)
        with patch('moesi.mem.time.sleep') as espera:
            self.assertEqual(memoria.readData('1010'), '0000')
            espera.assert_not_called()
            espera.side_effect = lambda _: self.assertEqual(
                memoria.readData('1010'), '0000')
            memoria.writeData('1010', 'FFFF')
            espera.assert_called_once_with(1)

        self.assertEqual(memoria.readData('1010'), 'FFFF')


if __name__ == '__main__':
    unittest.main()
