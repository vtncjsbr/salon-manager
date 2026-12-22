from django.shortcuts import render

# Create your views here.
def homepage(requests):
    return render(requests, 'homepage.html')

def consulta_cortes(requests):
    return render(requests, 'consulta_cortes.html')

def consulta_financeiro(requests):
    return render(requests, 'consulta_financeiro.html')

def marcar_manualmente(requests):
    return render(requests, 'marcar_manualmente.html')

def lancamento_financeiro(requests):
    return render(requests, 'lancamento_financeiro.html')