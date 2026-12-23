class CONTROLLER:

    def __init__(self, initCache, initBus):
        self.bus = initBus
        self.cache = initCache
        initBus.addController(self)

    def write(self, ledir, data):
        resp = self.cache.getData(ledir)
        if resp[0] not in ('ReadMiss', 'I'):  # HIT con línea válida
            self.cache.setData(ledir, data)
            self.bus.invalidateAlert(ledir)
            self.cache.set_EC(ledir, 'M')
            return data

        # MISS, o línea I con la misma etiqueta (se trata como fallo)
        ec_previa = self.cache.get_EC(ledir)
        if ec_previa in ('I', 'S'):
            self.cache.justSetData(ledir, data)
            self.bus.invalidateAlert(ledir)
            self.cache.set_EC(ledir, 'M')
            return data

        # Línea previa en M/O/E: write-back de la línea desalojada
        self.bus.WB(self.cache.get_ledir(ledir), self.cache.getDataWB(ledir))
        self.cache.justSetData(ledir, data)
        self.bus.invalidateAlert(ledir)
        self.cache.set_EC(ledir, 'M')
        return [data]

    def update_EC(self, ledir, ec):
        self.cache.set_EC(ledir, ec)

    def writeBackMem(self, ledir, data):
        self.bus.WB(self.cache.get_ledir(ledir), data)

    def invalidate(self, ledir):
        # Solo invalida si la línea contiene esta dirección; no descarta otra
        if self.cache.get_ledir(ledir) == ledir:
            self.cache.set_EC(ledir, 'I')

    def read(self, ledir):
        resp = self.cache.getData(ledir)
        if resp[0] not in ('ReadMiss', 'I'):  # HIT
            return resp[1]

        # MISS, o línea I con la misma etiqueta: pedir la línea al bus
        ec_previa = self.cache.get_EC(ledir)
        dir_previa = self.cache.get_ledir(ledir)
        data_previa = self.cache.getDataWB(ledir)

        dato, nuevo_ec, hubo_wb = self.bus.readMiss_Alert(ledir)

        if ec_previa in ('M', 'O'):
            self.bus.WB(dir_previa, data_previa)
            hubo_wb = True
        self.cache.justSetData(ledir, dato)
        self.cache.set_EC(ledir, nuevo_ec)
        return [dato] if hubo_wb else dato

    def controllerGet(self, ledir):
        resp = self.cache.getData(ledir)
        if resp[0] in ('ReadMiss', 'I'):
            return []
        return resp + [self]
