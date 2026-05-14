from django.urls import path
from . import views

urlpatterns = [
    path('lista/', views.lista_encomiendas, name='lista_encomiendas'),
    path('nuevo/', views.encomienda_create, name='encomienda_create'),
    path('lote/', views.ver_lote, name='ver_lote'),
    path('lote/quitar/<str:encomienda_id>/', views.quitar_del_lote, name='quitar_del_lote'),
    path('lote/confirmar/', views.confirmar_lote, name='confirmar_lote'),
    path('detalle/<int:pk>/', views.encomienda_detalle, name='encomienda_detalle'),
]