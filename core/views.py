from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count, Q, Avg, Max, Min
from django.core.paginator import Paginator
from django.utils import timezone

from .models import (
    Incident, SensorReading, RiskAssessment,
    EmergencyAlert, RescueUnit, InventoryItem,
)
from .forms import (
    IncidentForm, EmergencyAlertForm, RescueUnitForm,
    InventoryItemForm, RiskAssessmentForm, SensorReadingForm,
)


# ═══════════════════════════════════════════════════════════════════════
#  DASHBOARD
# ═══════════════════════════════════════════════════════════════════════
@login_required
def dashboard(request):
    context = {
        'active_incidents': Incident.objects.filter(status='ongoing').count(),
        'total_incidents': Incident.objects.count(),
        'rescued_total': Incident.objects.aggregate(total=Sum('rescued_count'))['total'] or 0,
        'evac_centers': Incident.objects.aggregate(total=Sum('evacuation_centers'))['total'] or 0,
        'active_alerts': EmergencyAlert.objects.filter(status='active').count(),
        'deployed_units': RescueUnit.objects.filter(status='deployed').count(),
        'available_units': RescueUnit.objects.filter(status='available').count(),
        'recent_incidents': Incident.objects.all()[:6],
        'recent_alerts': EmergencyAlert.objects.all()[:5],
        'low_stock_items': InventoryItem.objects.all()[:10],
        'high_risk_areas': RiskAssessment.objects.filter(
            risk_level__in=['High', 'Very High']
        ).order_by('-risk_index')[:5],
    }
    return render(request, 'dashboard/index.html', context)


# ═══════════════════════════════════════════════════════════════════════
#  INCIDENTS — CRUD
# ═══════════════════════════════════════════════════════════════════════
@login_required
def incident_list(request):
    qs = Incident.objects.all()

    search = request.GET.get('search', '')
    status = request.GET.get('status', '')
    itype = request.GET.get('type', '')

    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(location__icontains=search))
    if status:
        qs = qs.filter(status=status)
    if itype:
        qs = qs.filter(type=itype)

    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'core/incidents/list.html', {
        'page_obj': page_obj,
        'search': search, 'status': status, 'itype': itype,
        'status_choices': Incident.STATUS_CHOICES,
        'type_choices': Incident.TYPE_CHOICES,
    })


@login_required
def incident_create(request):
    form = IncidentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Incident reported successfully.')
        return redirect('core:incident_list')
    return render(request, 'core/incidents/form.html', {'form': form, 'is_edit': False})


@login_required
def incident_update(request, pk):
    obj = get_object_or_404(Incident, pk=pk)
    form = IncidentForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Incident updated successfully.')
        return redirect('core:incident_list')
    return render(request, 'core/incidents/form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def incident_detail(request, pk):
    obj = get_object_or_404(Incident, pk=pk)
    return render(request, 'core/incidents/detail.html', {'obj': obj})


@login_required
def incident_delete(request, pk):
    obj = get_object_or_404(Incident, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Incident deleted.')
        return redirect('core:incident_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'back_url': 'core:incident_list'})


# ═══════════════════════════════════════════════════════════════════════
#  EMERGENCY ALERTS — CRUD
# ═══════════════════════════════════════════════════════════════════════
@login_required
def alert_list(request):
    qs = EmergencyAlert.objects.all()
    active_alert = qs.filter(status='active').first()

    level = request.GET.get('level', '')
    if level:
        qs = qs.filter(level=level)

    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    channels_display = [
        {'id': 'sms', 'label': 'SMS'},
        {'id': 'email', 'label': 'Email'},
        {'id': 'push', 'label': 'Push Notification'},
        {'id': 'siren', 'label': 'Siren'},
        {'id': 'social_media', 'label': 'Social Media'},
    ]

    return render(request, 'core/alerts/list.html', {
        'page_obj': page_obj,
        'active_alert': active_alert,
        'level': level,
        'level_choices': EmergencyAlert.LEVEL_CHOICES,
        'channels_display': channels_display,
    })


@login_required
def alert_create(request):
    form = EmergencyAlertForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        alert = form.save(commit=False)
        alert.channels = form.cleaned_data['channels']
        alert.sent_by = request.user
        alert.save()
        messages.success(request, 'Alert created successfully.')
        return redirect('core:alert_list')
    return render(request, 'core/alerts/form.html', {'form': form, 'is_edit': False})


@login_required
def alert_update(request, pk):
    obj = get_object_or_404(EmergencyAlert, pk=pk)
    form = EmergencyAlertForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        alert = form.save(commit=False)
        alert.channels = form.cleaned_data['channels']
        alert.save()
        messages.success(request, 'Alert updated successfully.')
        return redirect('core:alert_list')
    return render(request, 'core/alerts/form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def alert_detail(request, pk):
    obj = get_object_or_404(EmergencyAlert, pk=pk)
    return render(request, 'core/alerts/detail.html', {'obj': obj})


@login_required
def alert_delete(request, pk):
    obj = get_object_or_404(EmergencyAlert, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Alert deleted.')
        return redirect('core:alert_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'back_url': 'core:alert_list'})


# ═══════════════════════════════════════════════════════════════════════
#  RESCUE UNITS — CRUD
# ═══════════════════════════════════════════════════════════════════════
@login_required
def rescue_list(request):
    qs = RescueUnit.objects.all()
    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)

    resources = {
        'rescue_team': qs.filter(type='rescue_team').aggregate(c=Sum('personnel_count'))['c'] or 0,
        'rescue_boat': qs.filter(type='rescue_boat').count(),
        'ambulance': qs.filter(type='ambulance').count(),
        'helicopter': qs.filter(type='helicopter').count(),
    }

    return render(request, 'core/rescue/list.html', {
        'units': qs, 'status': status,
        'status_choices': RescueUnit.STATUS_CHOICES,
        'resources': resources,
    })


@login_required
def rescue_create(request):
    form = RescueUnitForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Rescue unit added successfully.')
        return redirect('core:rescue_list')
    return render(request, 'core/rescue/form.html', {'form': form, 'is_edit': False})


@login_required
def rescue_update(request, pk):
    obj = get_object_or_404(RescueUnit, pk=pk)
    form = RescueUnitForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Rescue unit updated successfully.')
        return redirect('core:rescue_list')
    return render(request, 'core/rescue/form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def rescue_delete(request, pk):
    obj = get_object_or_404(RescueUnit, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Rescue unit removed.')
        return redirect('core:rescue_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'back_url': 'core:rescue_list'})


# ═══════════════════════════════════════════════════════════════════════
#  INVENTORY — CRUD
# ═══════════════════════════════════════════════════════════════════════
@login_required
def inventory_list(request):
    qs = InventoryItem.objects.all()
    category = request.GET.get('category', '')
    if category:
        qs = qs.filter(category=category)

    summary = [
        {'label': 'Rescue Boats', 'item': qs.filter(name__icontains='Rescue Boat').first()},
        {'label': 'Life Vests', 'item': qs.filter(name__icontains='Life Vest').first()},
        {'label': 'Medical Kits', 'item': qs.filter(name__icontains='Medical Kit').first()},
        {'label': 'Generators', 'item': qs.filter(name__icontains='Generator').first()},
    ]

    return render(request, 'core/inventory/list.html', {
        'items': qs, 'category': category,
        'category_choices': InventoryItem.CATEGORY_CHOICES,
        'summary': summary,
    })


@login_required
def inventory_create(request):
    form = InventoryItemForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Inventory item added successfully.')
        return redirect('core:inventory_list')
    return render(request, 'core/inventory/form.html', {'form': form, 'is_edit': False})


@login_required
def inventory_update(request, pk):
    obj = get_object_or_404(InventoryItem, pk=pk)
    form = InventoryItemForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Inventory item updated successfully.')
        return redirect('core:inventory_list')
    return render(request, 'core/inventory/form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def inventory_delete(request, pk):
    obj = get_object_or_404(InventoryItem, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Inventory item deleted.')
        return redirect('core:inventory_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'back_url': 'core:inventory_list'})


# ═══════════════════════════════════════════════════════════════════════
#  RISK ASSESSMENTS — CRUD
# ═══════════════════════════════════════════════════════════════════════
@login_required
def risk_list(request):
    qs = RiskAssessment.objects.all()
    hazard = request.GET.get('hazard', '')
    if hazard:
        qs = qs.filter(hazard_type=hazard)

    return render(request, 'core/risk/list.html', {
        'assessments': qs, 'hazard': hazard,
        'hazard_choices': RiskAssessment.HAZARD_CHOICES,
    })


@login_required
def risk_create(request):
    form = RiskAssessmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Risk assessment recorded.')
        return redirect('core:risk_list')
    return render(request, 'core/risk/form.html', {'form': form, 'is_edit': False})


@login_required
def risk_update(request, pk):
    obj = get_object_or_404(RiskAssessment, pk=pk)
    form = RiskAssessmentForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Risk assessment updated.')
        return redirect('core:risk_list')
    return render(request, 'core/risk/form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def risk_detail(request, pk):
    obj = get_object_or_404(RiskAssessment, pk=pk)
    return render(request, 'core/risk/detail.html', {'obj': obj})


@login_required
def risk_delete(request, pk):
    obj = get_object_or_404(RiskAssessment, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Risk assessment deleted.')
        return redirect('core:risk_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'back_url': 'core:risk_list'})


# ═══════════════════════════════════════════════════════════════════════
#  SENSOR READINGS — CRUD (Weather Data Collection)
# ═══════════════════════════════════════════════════════════════════════
@login_required
def sensor_list(request):
    qs = SensorReading.objects.all()[:100]
    return render(request, 'core/sensors/list.html', {'readings': qs})


@login_required
def sensor_create(request):
    form = SensorReadingForm(request.POST or None, initial={'recorded_at': timezone.now()})
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Sensor reading recorded.')
        return redirect('core:sensor_list')
    return render(request, 'core/sensors/form.html', {'form': form, 'is_edit': False})


@login_required
def sensor_update(request, pk):
    obj = get_object_or_404(SensorReading, pk=pk)
    form = SensorReadingForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Sensor reading updated.')
        return redirect('core:sensor_list')
    return render(request, 'core/sensors/form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def sensor_delete(request, pk):
    obj = get_object_or_404(SensorReading, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Sensor reading deleted.')
        return redirect('core:sensor_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'back_url': 'core:sensor_list'})


# ═══════════════════════════════════════════════════════════════════════
#  GIS MAPPING & VISUALIZATION
# ═══════════════════════════════════════════════════════════════════════
import json as _json
from .models import GisLayer, GisSite
from .forms import GisLayerForm, GisSiteForm


@login_required
def gis_map(request):
    """Main GIS map view — renders Leaflet map with all layers."""
    layers = GisLayer.objects.prefetch_related('sites').filter(is_visible=True)

    # Build GeoJSON-style data for each layer type
    layer_data = {}
    for layer in GisLayer.objects.all():
        layer_data[layer.id] = {
            'id':    layer.id,
            'name':  layer.name,
            'type':  layer.layer_type,
            'color': layer.color,
            'visible': layer.is_visible,
            'sites': [
                {
                    'id':       s.id,
                    'name':     s.name,
                    'lat':      float(s.latitude),
                    'lng':      float(s.longitude),
                    'risk':     s.risk_level or '',
                    'color':    s.risk_color,
                    'address':  s.address or '',
                    'capacity': s.capacity,
                    'notes':    s.notes or '',
                }
                for s in layer.sites.filter(is_active=True)
            ]
        }

    all_layers = GisLayer.objects.all()
    return render(request, 'core/gis/map.html', {
        'layer_data_json': _json.dumps(layer_data),
        'all_layers':      all_layers,
        'total_sites':     GisSite.objects.filter(is_active=True).count(),
        'total_layers':    all_layers.count(),
    })


@login_required
def gis_layer_list(request):
    layers = GisLayer.objects.prefetch_related('sites')
    return render(request, 'core/gis/layer_list.html', {'layers': layers})


@login_required
def gis_layer_create(request):
    form = GisLayerForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'GIS layer created.')
        return redirect('core:gis_layer_list')
    return render(request, 'core/gis/layer_form.html', {'form': form, 'is_edit': False})


@login_required
def gis_layer_update(request, pk):
    obj = get_object_or_404(GisLayer, pk=pk)
    form = GisLayerForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'GIS layer updated.')
        return redirect('core:gis_layer_list')
    return render(request, 'core/gis/layer_form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def gis_layer_delete(request, pk):
    obj = get_object_or_404(GisLayer, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'GIS layer deleted.')
        return redirect('core:gis_layer_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'back_url': 'core:gis_layer_list'})


@login_required
def gis_site_create(request):
    form = GisSiteForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Map site added.')
        return redirect('core:gis_map')
    return render(request, 'core/gis/site_form.html', {'form': form, 'is_edit': False})


@login_required
def gis_site_update(request, pk):
    obj = get_object_or_404(GisSite, pk=pk)
    form = GisSiteForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Map site updated.')
        return redirect('core:gis_map')
    return render(request, 'core/gis/site_form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def gis_site_delete(request, pk):
    obj = get_object_or_404(GisSite, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Map site deleted.')
        return redirect('core:gis_map')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'back_url': 'core:gis_map'})


# ─── API: return all site data as JSON for live map refresh ───────────
from django.http import JsonResponse as _JsonResponse


@login_required
def gis_api_sites(request):
    sites = GisSite.objects.select_related('layer').filter(is_active=True)
    data = [
        {
            'id':       s.id,
            'name':     s.name,
            'lat':      float(s.latitude),
            'lng':      float(s.longitude),
            'type':     s.layer.layer_type,
            'layer':    s.layer.name,
            'color':    s.layer.color,
            'risk':     s.risk_level or '',
            'risk_color': s.risk_color,
            'address':  s.address or '',
            'capacity': s.capacity,
        }
        for s in sites
    ]
    return _JsonResponse({'sites': data})


# ═══════════════════════════════════════════════════════════════════════
#  HISTORICAL WEATHER DATA
# ═══════════════════════════════════════════════════════════════════════
from .models import WeatherStation, HistoricalWeather
from .forms import WeatherStationForm, HistoricalWeatherForm
from django.db.models import Avg, Max, Min
import datetime as _dt


@login_required
def weather_history_dashboard(request):
    """Historical weather overview — chart data + summary stats."""
    stations = WeatherStation.objects.filter(is_active=True)

    selected_station_id = request.GET.get('station')
    selected_station    = None
    chart_data          = {}
    stats               = {}

    if selected_station_id:
        selected_station = get_object_or_404(WeatherStation, pk=selected_station_id)
    elif stations.exists():
        selected_station = stations.first()

    if selected_station:
        # Last 30 days of records
        end_date   = _dt.date.today()
        start_date = end_date - _dt.timedelta(days=29)

        records = HistoricalWeather.objects.filter(
            station=selected_station,
            recorded_date__range=[start_date, end_date]
        ).order_by('recorded_date')

        dates      = [str(r.recorded_date) for r in records]
        rainfall   = [float(r.rainfall_mm) for r in records]
        temp_max   = [float(r.temp_max) if r.temp_max else None for r in records]
        temp_min   = [float(r.temp_min) if r.temp_min else None for r in records]
        humidity   = [r.humidity_avg for r in records]

        chart_data = {
            'dates':    dates,
            'rainfall': rainfall,
            'temp_max': temp_max,
            'temp_min': temp_min,
            'humidity': humidity,
        }

        agg = records.aggregate(
            total_rain=Sum('rainfall_mm'),
            avg_temp=Avg('temp_avg'),
            max_temp=Max('temp_max'),
            min_temp=Min('temp_min'),
            avg_humidity=Avg('humidity_avg'),
        )
        stats = {
            'total_rain':  round(float(agg['total_rain'] or 0), 1),
            'avg_temp':    round(float(agg['avg_temp'] or 0), 1),
            'max_temp':    round(float(agg['max_temp'] or 0), 1),
            'min_temp':    round(float(agg['min_temp'] or 0), 1),
            'avg_humidity':round(float(agg['avg_humidity'] or 0), 1),
            'record_count':records.count(),
        }

    return render(request, 'core/weather_history/dashboard.html', {
        'stations':          stations,
        'selected_station':  selected_station,
        'chart_data_json':   _json.dumps(chart_data),
        'stats':             stats,
    })


@login_required
def weather_history_list(request):
    qs = HistoricalWeather.objects.select_related('station').all()

    station_id = request.GET.get('station')
    date_from  = request.GET.get('date_from')
    date_to    = request.GET.get('date_to')

    if station_id:
        qs = qs.filter(station_id=station_id)
    if date_from:
        qs = qs.filter(recorded_date__gte=date_from)
    if date_to:
        qs = qs.filter(recorded_date__lte=date_to)

    paginator = Paginator(qs, 20)
    page_obj  = paginator.get_page(request.GET.get('page'))

    return render(request, 'core/weather_history/list.html', {
        'page_obj':  page_obj,
        'stations':  WeatherStation.objects.all(),
        'station_id': station_id,
        'date_from': date_from,
        'date_to':   date_to,
    })


@login_required
def weather_history_create(request):
    form = HistoricalWeatherForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Weather record added.')
        return redirect('core:weather_history_list')
    return render(request, 'core/weather_history/form.html', {'form': form, 'is_edit': False})


@login_required
def weather_history_update(request, pk):
    obj  = get_object_or_404(HistoricalWeather, pk=pk)
    form = HistoricalWeatherForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Weather record updated.')
        return redirect('core:weather_history_list')
    return render(request, 'core/weather_history/form.html', {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def weather_history_delete(request, pk):
    obj = get_object_or_404(HistoricalWeather, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Weather record deleted.')
        return redirect('core:weather_history_list')
    return render(request, 'core/confirm_delete.html',
                  {'obj': obj, 'back_url': 'core:weather_history_list'})


@login_required
def station_list(request):
    stations = WeatherStation.objects.all()
    return render(request, 'core/weather_history/station_list.html', {'stations': stations})


@login_required
def station_create(request):
    form = WeatherStationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Weather station added.')
        return redirect('core:station_list')
    return render(request, 'core/weather_history/station_form.html', {'form': form, 'is_edit': False})


@login_required
def station_update(request, pk):
    obj  = get_object_or_404(WeatherStation, pk=pk)
    form = WeatherStationForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Station updated.')
        return redirect('core:station_list')
    return render(request, 'core/weather_history/station_form.html',
                  {'form': form, 'is_edit': True, 'obj': obj})


@login_required
def station_delete(request, pk):
    obj = get_object_or_404(WeatherStation, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Station deleted.')
        return redirect('core:station_list')
    return render(request, 'core/confirm_delete.html',
                  {'obj': obj, 'back_url': 'core:station_list'})
