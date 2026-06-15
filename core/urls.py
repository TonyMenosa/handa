from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    # Incidents
    path('incidents/', views.incident_list, name='incident_list'),
    path('incidents/new/', views.incident_create, name='incident_create'),
    path('incidents/<int:pk>/', views.incident_detail, name='incident_detail'),
    path('incidents/<int:pk>/edit/', views.incident_update, name='incident_update'),
    path('incidents/<int:pk>/delete/', views.incident_delete, name='incident_delete'),

    # Emergency Alerts
    path('alerts/', views.alert_list, name='alert_list'),
    path('alerts/new/', views.alert_create, name='alert_create'),
    path('alerts/<int:pk>/', views.alert_detail, name='alert_detail'),
    path('alerts/<int:pk>/edit/', views.alert_update, name='alert_update'),
    path('alerts/<int:pk>/delete/', views.alert_delete, name='alert_delete'),

    # Rescue Units
    path('rescue/', views.rescue_list, name='rescue_list'),
    path('rescue/new/', views.rescue_create, name='rescue_create'),
    path('rescue/<int:pk>/edit/', views.rescue_update, name='rescue_update'),
    path('rescue/<int:pk>/delete/', views.rescue_delete, name='rescue_delete'),

    # Inventory
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/new/', views.inventory_create, name='inventory_create'),
    path('inventory/<int:pk>/edit/', views.inventory_update, name='inventory_update'),
    path('inventory/<int:pk>/delete/', views.inventory_delete, name='inventory_delete'),

    # Risk Assessments
    path('risk/', views.risk_list, name='risk_list'),
    path('risk/new/', views.risk_create, name='risk_create'),
    path('risk/<int:pk>/', views.risk_detail, name='risk_detail'),
    path('risk/<int:pk>/edit/', views.risk_update, name='risk_update'),
    path('risk/<int:pk>/delete/', views.risk_delete, name='risk_delete'),

    # Sensor Readings
    path('sensors/', views.sensor_list, name='sensor_list'),
    path('sensors/new/', views.sensor_create, name='sensor_create'),
    path('sensors/<int:pk>/edit/', views.sensor_update, name='sensor_update'),
    path('sensors/<int:pk>/delete/', views.sensor_delete, name='sensor_delete'),

    # GIS Mapping
    path('gis/', views.gis_map, name='gis_map'),
    path('gis/api/sites/', views.gis_api_sites, name='gis_api_sites'),
    path('gis/layers/', views.gis_layer_list, name='gis_layer_list'),
    path('gis/layers/new/', views.gis_layer_create, name='gis_layer_create'),
    path('gis/layers/<int:pk>/edit/', views.gis_layer_update, name='gis_layer_update'),
    path('gis/layers/<int:pk>/delete/', views.gis_layer_delete, name='gis_layer_delete'),
    path('gis/sites/new/', views.gis_site_create, name='gis_site_create'),
    path('gis/sites/<int:pk>/edit/', views.gis_site_update, name='gis_site_update'),
    path('gis/sites/<int:pk>/delete/', views.gis_site_delete, name='gis_site_delete'),

    # Historical Weather Data
    path('weather/', views.weather_history_dashboard, name='weather_history_dashboard'),
    path('weather/records/', views.weather_history_list, name='weather_history_list'),
    path('weather/records/new/', views.weather_history_create, name='weather_history_create'),
    path('weather/records/<int:pk>/edit/', views.weather_history_update, name='weather_history_update'),
    path('weather/records/<int:pk>/delete/', views.weather_history_delete, name='weather_history_delete'),
    path('weather/stations/', views.station_list, name='station_list'),
    path('weather/stations/new/', views.station_create, name='station_create'),
    path('weather/stations/<int:pk>/edit/', views.station_update, name='station_update'),
    path('weather/stations/<int:pk>/delete/', views.station_delete, name='station_delete'),
]
