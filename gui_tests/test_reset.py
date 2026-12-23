import threading
import tkinter as tk
import unittest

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


if __name__ == '__main__':
    unittest.main()
