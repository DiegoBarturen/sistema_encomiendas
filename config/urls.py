from django.contrib import admin
from django.urls import path, include
from core.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('cuentas/', include('accounts.urls')),
    path('envios/', include('envios.urls')), 
    path('accounts/', include('allauth.urls')),
]