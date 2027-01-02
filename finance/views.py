from django.shortcuts import render
from .models import Transaction
from django.db.models import Sum
from django.http import JsonResponse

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

    data_inicio = request.GET.get("data_inicio_resumo",'')
    data_final = request.GET.get("data_final_resumo",'')

    consulta_resumo = Transaction.objects.all()

    if data_inicio:
        consulta_resumo = consulta_resumo.filter(date__gte=data_inicio)
    if data_final:
        consulta_resumo = consulta_resumo.filter(date__lte=data_final)

    receita = (consulta_resumo
        .filter(type__in=['receita_consumo','receita_corte'])
        .aggregate(total=Sum('amount'))['total'] or 0
    )
    despesa = (consulta_resumo
        .filter(type__in=['despesa'])
        .aggregate(total=Sum('amount'))['total'] or 0
    )

    return JsonResponse({'receita':receita, 'despesa': despesa})

#################################### lancamento_financeiro ####################################
def lancamento_financeiro(request):
    return render(request, 'lancamento_financeiro.html')
