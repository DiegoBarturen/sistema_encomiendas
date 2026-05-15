from rest_framework import serializers
from .models import Encomienda
from clientes.serializers import ClienteSerializer
from rutas.serializers import RutaSerializer

class EncomiendaSerializer(serializers.ModelSerializer):
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    
    remitente = ClienteSerializer(read_only=True)
    destinatario = ClienteSerializer(read_only=True)
    ruta = RutaSerializer(read_only=True)
    
    class Meta:
        model = Encomienda
        fields = [
            'id', 'codigo', 'descripcion', 'peso_kg', 'volumen_cm3',
            'remitente', 'destinatario', 'ruta', 'estado', 'estado_display', 
            'costo_envio', 'fecha_registro', 'fecha_entrega_est'
        ]
        read_only_fields = ['codigo', 'costo_envio', 'fecha_registro']

    def validate_peso_kg(self, value):
        if value <= 0:
            raise serializers.ValidationError("Error en la API: El peso de la encomienda debe ser mayor a 0 kg.")
        return value

    def validate(self, data):
        volumen = data.get('volumen_cm3')
        if volumen is not None and volumen < 0:
            raise serializers.ValidationError({
                "volumen_cm3": "Error en la API: El volumen no puede ser un número negativo."
            })
        return data