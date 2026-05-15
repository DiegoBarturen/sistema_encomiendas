from django.urls import path
from . import views
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EncomiendaViewSet

router_v1 = DefaultRouter()
router_v1.register(r'encomiendas', EncomiendaViewSet, basename='encomienda')

urlpatterns = [
    path('lista/', views.lista_encomiendas, name='lista_encomiendas'),
    path('nuevo/', views.encomienda_create, name='encomienda_create'),
    path('lote/', views.ver_lote, name='ver_lote'),
    path('lote/quitar/<str:encomienda_id>/', views.quitar_del_lote, name='quitar_del_lote'),
    path('lote/confirmar/', views.confirmar_lote, name='confirmar_lote'),
    path('detalle/<int:pk>/', views.encomienda_detalle, name='encomienda_detalle'),
    path('api/v1/', include(router_v1.urls)),
]