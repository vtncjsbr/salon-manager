from django.shortcuts import render

# Create your views here.
def consulta_financeiro(requests):
    return render(requests, 'consulta_financeiro.html')

def lancamento_financeiro(requests):
    return render(requests, 'lancamento_financeiro.html')
