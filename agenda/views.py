from django.shortcuts import render
from .models import Appointment, STATUS_CHOICES
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate

# Create your views here.
#################################### HOMEPAGE ####################################
def homepage(request):
    quinta, domingo = semana_atual()

    agendados = (
        Appointment.objects
        .filter(start_at__date__range=(quinta, domingo), status="agendado")
        .select_related('attendee','service')
        .order_by('start_at')
    )
    valores = (
        Appointment.objects
        .filter(start_at__date__range=(quinta, domingo), status__in=["agendado","concluido"])
        .select_related('service')
        .order_by('start_at')
    )
    return render(request, "homepage.html", {'agendados': agendados, 'valores':valores})

def semana_atual():
    """Retorna a quinta e o domingo da semana atual."""
    hoje = timezone.localdate()
    segunda = hoje - timedelta(days=hoje.weekday())
    quinta = segunda + timedelta(days=3)
    domingo = segunda + timedelta(days=6)
    return quinta, domingo


def homepage_grafico_agendado(request):
    quinta, domingo = semana_atual()

    qtd_por_dia = (
        Appointment.objects
        .filter(
            start_at__date__range=(quinta, domingo),
            status__in=['agendado','concluido'],
        )
        .annotate(dia=TruncDate("start_at"))       # tira a hora, deixa só a data
        .values('dia')                         # agrupa por esse campo
        .annotate(total=Count("id"))           # conta os cortes de cada grupo
        .order_by("dia")
    )
    return JsonResponse({"dados": list(qtd_por_dia)})

def homepage_grafico_valores(request):
    quinta, domingo = semana_atual()

    valores_por_dia = (
        Appointment.objects
        .filter(
            start_at__date__range=(quinta,domingo),
            status__in=["agendado","concluido"]
        )
        .select_related('service')
        .annotate(dia=TruncDate("start_at"))
        .values('dia')
        .annotate(total=Sum("service__price"))
        .order_by('dia')
    )
    return JsonResponse({"dados": list(valores_por_dia)})

#################################### consulta_cortes ####################################

def consulta_cortes(request):
    status_selecionados = request.GET.getlist("status")
    if 'filtrar' in request.GET:
        consultas = (
            Appointment.objects
            .select_related('attendee__client', 'service')
            .order_by('-start_at')
        )
        
        if status_selecionados:
            consultas = consultas.filter(status__in=status_selecionados)

    else:
        consultas = Appointment.objects.none()

    contexto = {
        'consultas': consultas,
        'status_choices': STATUS_CHOICES,
        'status_selecionados': status_selecionados
    }
    return render(request, 'consulta_cortes.html', contexto)

#################################### marcar_manualmente ####################################

def marcar_manualmente(request):
    return render(request, 'marcar_manualmente.html')
