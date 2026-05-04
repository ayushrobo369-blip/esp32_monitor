from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import PowerReading, CameraSnapshot

@admin.register(PowerReading)
class PowerReadingAdmin(admin.ModelAdmin):
    list_display  = ['timestamp','voltage','current','power',
                     'frequency','pf','cut_count','relay_on','has_error']
    list_filter   = ['relay_on','has_error']
    search_fields = ['timestamp']
    ordering      = ['-timestamp']

@admin.register(CameraSnapshot)
class CameraSnapshotAdmin(admin.ModelAdmin):
    list_display = ['timestamp','image']
    ordering     = ['-timestamp']