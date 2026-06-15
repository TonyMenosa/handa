from django.contrib import admin
from .models import Incident, SensorReading, RiskAssessment, EmergencyAlert, RescueUnit, InventoryItem


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ['title', 'type', 'status', 'location', 'occurred_at']
    list_filter = ['type', 'status']
    search_fields = ['title', 'location']


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ['station_name', 'location', 'source', 'temperature', 'rainfall', 'recorded_at']
    list_filter = ['source']
    search_fields = ['station_name', 'location']


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    list_display = ['location', 'hazard_type', 'risk_index', 'risk_level', 'assessed_at']
    list_filter = ['hazard_type', 'risk_level']


@admin.register(EmergencyAlert)
class EmergencyAlertAdmin(admin.ModelAdmin):
    list_display = ['title', 'level', 'status', 'issued_at']
    list_filter = ['level', 'status']


@admin.register(RescueUnit)
class RescueUnitAdmin(admin.ModelAdmin):
    list_display = ['unit_code', 'type', 'status', 'assigned_zone']
    list_filter = ['type', 'status']


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'total_quantity', 'available_quantity']
    list_filter = ['category']


from .models import GisLayer, GisSite, WeatherStation, HistoricalWeather


class GisSiteInline(admin.TabularInline):
    model = GisSite
    extra = 0
    fields = ['name', 'latitude', 'longitude', 'risk_level', 'is_active']


@admin.register(GisLayer)
class GisLayerAdmin(admin.ModelAdmin):
    list_display  = ['name', 'layer_type', 'color', 'is_visible']
    list_filter   = ['layer_type', 'is_visible']
    inlines       = [GisSiteInline]


@admin.register(GisSite)
class GisSiteAdmin(admin.ModelAdmin):
    list_display  = ['name', 'layer', 'risk_level', 'latitude', 'longitude', 'is_active']
    list_filter   = ['layer__layer_type', 'risk_level', 'is_active']
    search_fields = ['name', 'address']


@admin.register(WeatherStation)
class WeatherStationAdmin(admin.ModelAdmin):
    list_display  = ['name', 'station_id', 'location', 'source', 'is_active']
    list_filter   = ['source', 'is_active']
    search_fields = ['name', 'station_id', 'location']


@admin.register(HistoricalWeather)
class HistoricalWeatherAdmin(admin.ModelAdmin):
    list_display  = ['recorded_date', 'station', 'condition', 'temp_max',
                     'temp_min', 'rainfall_mm', 'humidity_avg']
    list_filter   = ['station', 'condition']
    date_hierarchy = 'recorded_date'
