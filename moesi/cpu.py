import numpy as np
import random
import time


class CPU:

    def __init__(self, idInit, initController, initClock, gui):
        self.id = idInit
        self.controller = initController
        self.clock = initClock
        self.inst = ''
        self.continuos_Flag = False
        self.gui = gui

    def set_continuos_Flag(self, newFlag):
        self.continuos_Flag = newFlag

    def genMemDir(self):
        # Poisson(9) acotado a 15: la memoria tiene direcciones 0000–1111 (0–15)
        memDir = min(int(np.random.poisson(lam=9)), 15)
        return "{0:04b}".format(memDir)

    def genDato(self):
        # 4 dígitos hexadecimales, igual que las celdas de memoria
        return '{:04X}'.format(random.randrange(0, 65536))

    def genInst(self):
        # Normal(0.5, 0.1) recortada a [0, 1] para que todo valor caiga en un tipo
        _type = float(np.clip(np.random.normal(50.0, 10) / 100, 0.0, 1.0))
        if 0.40 <= _type < 0.60:
            inst = 'P'+str(self.id)+': CALC'
        else:
            memDir = self.genMemDir()
            if _type < 0.40:
                inst = 'P'+str(self.id)+': READ ' + memDir
            else:
                dato = self.genDato()
                inst = 'P'+str(self.id)+': WRITE ' + memDir + ' ' + dato
        self.inst = inst

    def _execute(self, inst):
        self.inst = inst
        self.gui.drawInst(self, inst)
        tinst = inst[4:].split(' ')
        op = tinst[0]
        if op == 'CALC':
            time.sleep(self.clock)
            self.gui.countInstruction(op)
            return
        ledir = tinst[1]
        # El bus serializa las transacciones: las CPUs no tocan cachés a la vez
        with self.controller.bus.lock:
            if op == 'WRITE':
                r = self.controller.write(ledir, tinst[2])
            else:
                r = self.controller.read(ledir)
        self.gui.countInstruction(op)
        if isinstance(r, list):  # hubo write-back
            self.gui.drawMem()
        self.gui.drawUpdateCacheAll()

    def compute(self):
        self.genInst()
        self._execute(self.inst)

    def continuosCompute(self):
        if self.continuos_Flag:
            self.compute()

    def manualCompute(self, manual_inst):
        self._execute(manual_inst)
