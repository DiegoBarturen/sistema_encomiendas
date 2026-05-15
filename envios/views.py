from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Encomienda, Empleado
from .forms import EncomiendaForm
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .lote import LoteEnvios
from .models import Encomienda, Empleado, Cliente, Ruta
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404
import uuid
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Encomienda
from config.choices import EstadoEnvio
from .serializers import EncomiendaSerializer
from rest_framework.permissions import IsAuthenticated

@login_required(login_url='/cuentas/login/')
def lista_encomiendas(request):
    """Vista para listar todas las encomiendas con paginación"""
    encomiendas_list = Encomienda.objects.select_related('remitente', 'destinatario', 'ruta').all()

    paginator = Paginator(encomiendas_list, 5) 
    page_number = request.GET.get('page')
    encomiendas = paginator.get_page(page_number)

    context = {
        'encomiendas': encomiendas,
    }
    return render(request, 'envios/lista.html', context)

@login_required(login_url='/cuentas/login/')
def encomienda_create(request):
    """Vista para agregar una encomienda al LOTE TEMPORAL"""
    if request.method == 'POST':
        form = EncomiendaForm(request.POST)
        if form.is_valid():
            lote = LoteEnvios(request)
            
            datos_encomienda = {
                'remitente_id': form.cleaned_data['remitente'].id,
                'remitente_nombre': str(form.cleaned_data['remitente']),
                'destinatario_id': form.cleaned_data['destinatario'].id,
                'destinatario_nombre': str(form.cleaned_data['destinatario']),
                'ruta_id': form.cleaned_data['ruta'].id,
                'ruta_nombre': str(form.cleaned_data['ruta']),
                'peso_kg': str(form.cleaned_data['peso_kg']),
                'volumen_cm3': str(form.cleaned_data['volumen_cm3']) if form.cleaned_data['volumen_cm3'] else '',
                'descripcion': form.cleaned_data['descripcion'],
            }
            
            lote.agregar(datos_encomienda)
            messages.success(request, '📦 Encomienda agregada al lote temporal.')
            
            return redirect('ver_lote')
    else:
        form = EncomiendaForm()
        
    return render(request, 'envios/formulario.html', {'form': form})

@login_required(login_url='/cuentas/login/')
def ver_lote(request):
    """Vista para mostrar las encomiendas pendientes en la memoria temporal"""
    lote = LoteEnvios(request)
    return render(request, 'envios/lote.html', {'lote': lote.lote})

@login_required(login_url='/cuentas/login/')
def quitar_del_lote(request, encomienda_id):
    """Vista para eliminar una encomienda específica del lote temporal"""
    lote = LoteEnvios(request)
    lote.eliminar(encomienda_id)
    messages.info(request, '🗑️ Encomienda retirada del lote.')
    return redirect('ver_lote')

@login_required(login_url='/cuentas/login/')
def confirmar_lote(request):
    """Vista para procesar todo el lote y guardarlo en la Base de Datos"""
    lote = LoteEnvios(request)
    
    if not lote.lote:
        messages.warning(request, 'El lote está vacío, no hay nada que confirmar.')
        return redirect('ver_lote')
        
    empleado_actual = Empleado.objects.first()
    

    for key, item in lote.lote.items():
        remitente = Cliente.objects.get(id=item['remitente_id'])
        destinatario = Cliente.objects.get(id=item['destinatario_id'])
        ruta = Ruta.objects.get(id=item['ruta_id'])
    
        nueva_encomienda = Encomienda.crear_con_costo_calculado(
            remitente=remitente,
            destinatario=destinatario,
            ruta=ruta,
            empleado=empleado_actual,
            descripcion=item['descripcion'],
            peso_kg=float(item['peso_kg']),
            volumen_cm3=float(item['volumen_cm3']) if item['volumen_cm3'] else None
        )
        
        try:
            asunto = f'Confirmación de Envío NATIVO #{nueva_encomienda.codigo}'
            html_content = render_to_string('emails/confirmacion.html', {'encomienda': nueva_encomienda})
            text_content = strip_tags(html_content) 
            correo_destino = 'cliente.prueba@gmail.com' 
            
            email = EmailMultiAlternatives(asunto, text_content, settings.DEFAULT_FROM_EMAIL, [correo_destino])
            email.attach_alternative(html_content, "text/html")
            email.send()
        except Exception as e:
            print(f"Error enviando correo: {e}")

    lote.limpiar()
    messages.success(request, '✅ ¡Lote de encomiendas confirmado y registrado con éxito!')
    
    return redirect('lista_encomiendas')

@login_required(login_url='/cuentas/login/')
def encomienda_detalle(request, pk):
    """Vista para ver el detalle de una encomienda y guardar historial"""
    encomienda = get_object_or_404(Encomienda, pk=pk)

    if 'encomiendas_vistas' not in request.session:
        request.session['encomiendas_vistas'] = []

    id_actual = str(encomienda.id)
    vistas = request.session['encomiendas_vistas']

    if id_actual in vistas:
        vistas.remove(id_actual)

    vistas.insert(0, id_actual)
    request.session['encomiendas_vistas'] = vistas[:5]
    request.session.modified = True

    recientes_ids = vistas[1:]
    recientes = Encomienda.objects.filter(id__in=recientes_ids)

    context = {
        'encomienda': encomienda,
        'recientes': recientes
    }
    return render(request, 'envios/detalle.html', context)

class EncomiendaViewSet(viewsets.ModelViewSet):
    queryset = Encomienda.objects.all()
    serializer_class = EncomiendaSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def en_transito(self, request):
        """
        Endpoint: GET /api/v1/encomiendas/en_transito/
        """
        encomiendas = self.get_queryset().filter(estado=EstadoEnvio.EN_TRANSITO)
        
        # Lógica de paginación de DRF
        page = self.paginate_queryset(encomiendas)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
            
        serializer = self.get_serializer(encomiendas, many=True)
        return Response(serializer.data)
