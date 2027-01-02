from django.urls import path, include
from .views import *

app_name = "finance" 
urlpatterns = [
    path('consulta_financeiro/', consulta_financeiro, name="consulta_financeiro"),
    path('lancamento_financeiro/', lancamento_financeiro, name="lancamento_financeiro"),
    path('resumo/', resumo_receita_despesa, name='resumo_receita_despesa')
]