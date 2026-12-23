import threading


class BUS:

    def __init__(self, initMem, on_write_back=None):
        self.mem = initMem
        self.on_write_back = on_write_back
        self.cachesController = set()
        # Serializa las transacciones: una sola operación de caché/bus a la vez
        self.lock = threading.RLock()

    def invalidateAlert(self, ledir):
        for cacheController in self.cachesController:
            cacheController.invalidate(ledir)

    def addController(self, newCacheController):
        self.cachesController.add(newCacheController)

    def removeController(self, cacheController):
        self.cachesController.discard(cacheController)

    def WB(self, ledir, data):
        self.mem.writeData(ledir, data)
        if self.on_write_back is not None:
            self.on_write_back()

    def readMiss_Alert(self, ledir):
        # Cada estado guarda una lista: (dato, controlador) de todos los que la tienen.
        # No hay clave 'I': una línea I no tiene copia válida que responder, y
        # CONTROLLER.controllerGet devuelve [] para ella, así que nunca llega aquí.
        # Se omite para que el diccionario refleje solo los estados que pueden
        # responder al snoop (M, O, E, S).
        respuestas = {'M': [], 'O': [], 'E': [], 'S': []}
        for cacheController in self.cachesController:
            resp = cacheController.controllerGet(ledir)  # [estado, dato, controlador]
            if resp:
                respuestas[resp[0]].append((resp[1], resp[2]))

        if respuestas['E']:
            for _, ctrl in respuestas['E']:
                ctrl.update_EC(ledir, 'S')
            return [respuestas['E'][0][0], 'S', False]

        if respuestas['O']:
            dato = respuestas['O'][0][0]
            self.WB(ledir, dato)
            return [dato, 'S', True]

        if respuestas['M']:
            for _, ctrl in respuestas['M']:
                ctrl.update_EC(ledir, 'O')
            return [respuestas['M'][0][0], 'S', False]

        return [self.read(ledir), 'E', False]

    def read(self, ledir):
        return self.mem.readData(ledir)
