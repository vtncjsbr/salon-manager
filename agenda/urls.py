from django.urls import path
from .views import *

app_name = "agenda"

urlpatterns = [
    path('', homepage, name="homepage"),
    path('consulta_cortes/', consulta_cortes, name="consulta_cortes"),
    path('consulta_financeiro/', consulta_financeiro, name="consulta_financeiro"),
    path('marcar_manualmente/', marcar_manualmente, name="marcar_manualmente"),
    path('lancamento_financeiro/', lancamento_financeiro, name="lancamento_financeiro") 
]