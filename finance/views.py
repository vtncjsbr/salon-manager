from django.shortcuts import render
from .models import Transaction

# Create your views here.
#################################### consulta_financeiro ####################################
def consulta_financeiro(request):

    data_inicio = request.GET.get("data_inicio")
    data_fim = request.GET.get("data_fim")

    if 'filtrar' in request.GET:
        consultas = (
            Transaction.objects
            .select_related('expense')
        )
        if data_inicio:
            consultas = consultas.filter(
                date__gte=data_inicio
            )
        if data_fim:
            consultas = consultas.filter(
                date__lte=data_fim
            )

    else:
        consultas = Transaction.objects.none()

    context = {
        'consultas': consultas, 
        'data_inicio': data_inicio,
        'data_fim': data_fim,
    }
    return render(request, 'consulta_financeiro.html', context)


def resumo_receita_despesa(request):

    return render(request, 'consulta_financeiro.html')

#################################### lancamento_financeiro ####################################
def lancamento_financeiro(request):
    return render(request, 'lancamento_financeiro.html')
