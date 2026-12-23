import threading
import tkinter as tk
import unittest
from unittest.mock import patch

from moesi.tkinterGUI import Application


class TestReset(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk no está disponible: {exc}")
        self.root.withdraw()
        self.app = Application(master=self.root)
        self.addCleanup(self.root.destroy)

    def test_reset_borra_historial_y_descarta_instrucciones_anteriores(self):
        old_cpu = self.app.p1
        for cpu in self.app._cpus():
            cpu.manualCompute(f'P{cpu.id}: WRITE 1010 FFFF')
        self.app.mainMem.writeData('0000', 'ABCD')

        worker = threading.Thread(
            target=old_cpu.manualCompute, args=('P1: WRITE 0010 AAAA',))
        worker.start()
        worker.join()

        self.app.resetButton.invoke()
        self.app._process_ui_queue()
        old_cpu.manualCompute('P1: WRITE 0100 BBBB')

        widgets = (self.app.instProc1, self.app.instProc2,
                   self.app.instProc3, self.app.instProc4)
        for widget in widgets:
            self.assertEqual(widget.get('1.0', 'end-1c'), '')
            self.assertEqual(str(widget.cget('state')), tk.DISABLED)
        self.assertEqual(self.app.mainMem.readData('0000'), '0000')

        self.app.p1.manualCompute('P1: WRITE 1010 CCCC')
        self.assertEqual(widgets[0].get('1.0', 'end-1c'),
                         'P1: WRITE 1010 CCCC\n')
        self.assertEqual(str(widgets[0].cget('state')), tk.DISABLED)

    def test_calc_usa_un_retraso_menor_que_un_segundo(self):
        with patch('moesi.cpu.time.sleep') as espera:
            self.app.p1.manualCompute('P1: CALC')

        espera.assert_called_once_with(self.app.p1.clock)
        self.assertGreater(self.app.p1.clock, 0)
        self.assertLess(self.app.p1.clock, 1)

    def comprobar_writeback_visible(self, cpu, instruccion):
        iniciado = threading.Event()
        continuar = threading.Event()
        self.addCleanup(continuar.set)

        def esperar(_):
            iniciado.set()
            continuar.wait(timeout=5)

        with patch('moesi.mem.time.sleep', side_effect=esperar) as espera:
            worker = threading.Thread(target=cpu.manualCompute, args=(instruccion,))
            worker.start()
            try:
                self.assertTrue(iniciado.wait(timeout=3))
                self.app._process_ui_queue()
                self.assertTrue(worker.is_alive())
                self.assertEqual(self.app.memBlock1010.get('1.0', 'end-1c'), '0000')
                self.assertIn(instruccion, getattr(self.app, f'instProc{cpu.id}').get('1.0', 'end-1c'))
            finally:
                continuar.set()
                worker.join(timeout=3)
            self.assertFalse(worker.is_alive())
            espera.assert_called_once_with(1)

        self.app._process_ui_queue()
        self.assertEqual(self.app.memBlock1010.get('1.0', 'end-1c'), 'FFFF')

    def test_writeback_por_desalojo_actualiza_la_interfaz(self):
        self.app.p1.manualCompute('P1: WRITE 1010 FFFF')
        self.comprobar_writeback_visible(self.app.p1, 'P1: WRITE 0000 EEEE')

    def test_writeback_desde_owned_actualiza_la_interfaz(self):
        self.app.p1.manualCompute('P1: WRITE 1010 FFFF')
        self.app.p2.manualCompute('P2: READ 1010')
        self.comprobar_writeback_visible(self.app.p3, 'P3: READ 1010')


if __name__ == '__main__':
    unittest.main()
