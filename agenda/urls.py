from django.urls import path
from .views import *

app_name = "agenda"

urlpatterns = [
    path('', homepage, name="homepage"),
    path('agenda/consulta_cortes/', consulta_cortes, name="consulta_cortes"),
    path('agenda/marcar_manualmente/', marcar_manualmente, name="marcar_manualmente"), 
    path('agenda/grafico_semana/', homepage_grafico_agendado, name="homepage_grafico_agendado"),
    path('agenda/grafico_valores', homepage_grafico_valores, name="homepage_grafico_valores")
]