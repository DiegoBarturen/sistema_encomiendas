import time

class LoteEnvios:
    def __init__(self, request):
        """Inicializa el lote temporal usando las sesiones de Django"""
        self.request = request
        self.session = request.session
        
        lote = self.session.get('lote_envios')
        
        if not lote:
            lote = self.session['lote_envios'] = {}
            
        self.lote = lote

    def agregar(self, datos_encomienda):
        """Agrega una nueva encomienda al lote temporal"""
        id_temp = str(int(time.time() * 1000))
        
        self.lote[id_temp] = datos_encomienda
        self.guardar()

    def eliminar(self, id_temp):
        """Elimina una encomienda específica del lote usando su ID temporal"""
        if id_temp in self.lote:
            del self.lote[id_temp]
            self.guardar()

    def guardar(self):
        """Avisa a Django que la sesión ha sido modificada y debe guardarse"""
        self.session['lote_envios'] = self.lote
        self.session.modified = True

    def limpiar(self):
        """Vacía todo el lote después de confirmar y guardar en la base de datos real"""
        self.session['lote_envios'] = {}
        self.session.modified = True