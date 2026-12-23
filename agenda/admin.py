from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Client)
admin.site.register(Service)
admin.site.register(Attendee)
admin.site.register(Appointment)
admin.site.register(ScheduleException)
admin.site.register(Workinghours)