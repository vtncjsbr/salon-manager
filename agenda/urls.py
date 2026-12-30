from django.urls import path
from .views import *

app_name = "agenda"

urlpatterns = [
    path('', homepage, name="homepage"),
    path('agenda/consulta_cortes/', consulta_cortes, name="consulta_cortes"),
    path('agenda/marcar_manualmente/', marcar_manualmente, name="marcar_manualmente"), 
    path('agenda/grafico_semana/', homepage_grafico, name="homepage_grafico")
]