from django import forms
from .models import Encomienda

class EncomiendaForm(forms.ModelForm):
    class Meta:
        model = Encomienda
        # Elegimos qué campos llenará el empleado (el costo y código se calculan solos)
        fields = ['remitente', 'destinatario', 'ruta', 'peso_kg', 'volumen_cm3', 'descripcion']
        widgets = {
            'remitente': forms.Select(attrs={'class': 'form-select'}),
            'destinatario': forms.Select(attrs={'class': 'form-select'}),
            'ruta': forms.Select(attrs={'class': 'form-select'}),
            'peso_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'volumen_cm3': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }