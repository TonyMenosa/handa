from django import forms
from .models import (
    Incident, EmergencyAlert, RescueUnit, InventoryItem,
    RiskAssessment, SensorReading,
    GisLayer, GisSite, WeatherStation, HistoricalWeather,
)


class StyledFormMixin:
    """Adds shared CSS classes to all visible fields."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            existing = field.widget.attrs.get('class', '')
            base = 'form-input'
            if isinstance(field.widget, forms.Textarea):
                base += ' form-textarea'
            if isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
                base += ' form-select'
            if isinstance(field.widget, forms.CheckboxSelectMultiple):
                base = 'form-checkbox-group'
            field.widget.attrs['class'] = (existing + ' ' + base).strip()


# ── Incidents ──────────────────────────────────────────────────────────
class IncidentForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Incident
        fields = ['title', 'type', 'status', 'location', 'occurred_at',
                  'rescued_count', 'evacuation_centers', 'description', 'reported_by']
        widgets = {
            'occurred_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['occurred_at'].input_formats = ['%Y-%m-%dT%H:%M']


# ── Emergency Alerts ───────────────────────────────────────────────────
class EmergencyAlertForm(StyledFormMixin, forms.ModelForm):
    channels = forms.MultipleChoiceField(
        choices=EmergencyAlert.CHANNEL_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = EmergencyAlert
        fields = ['title', 'message', 'level', 'channels', 'status',
                  'issued_at', 'expires_at', 'affected_area']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
            'issued_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'expires_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['issued_at'].input_formats = ['%Y-%m-%dT%H:%M']
        self.fields['expires_at'].input_formats = ['%Y-%m-%dT%H:%M']
        self.fields['expires_at'].required = False
        if self.instance and self.instance.pk:
            self.fields['channels'].initial = self.instance.channels


# ── Rescue Units ───────────────────────────────────────────────────────
class RescueUnitForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = RescueUnit
        fields = ['unit_code', 'type', 'personnel_count', 'status',
                  'assigned_zone', 'current_lat', 'current_lng', 'eta_minutes', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


# ── Inventory ──────────────────────────────────────────────────────────
class InventoryItemForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = InventoryItem
        fields = ['name', 'category', 'total_quantity', 'available_quantity',
                  'unit', 'location', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned = super().clean()
        total = cleaned.get('total_quantity')
        available = cleaned.get('available_quantity')
        if total is not None and available is not None and available > total:
            raise forms.ValidationError('Available quantity cannot exceed total quantity.')
        return cleaned


# ── Risk Assessments ───────────────────────────────────────────────────
class RiskAssessmentForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = RiskAssessment
        fields = ['location', 'hazard_type', 'risk_index',
                  'factor_1_label', 'factor_1_score',
                  'factor_2_label', 'factor_2_score',
                  'factor_3_label', 'factor_3_score',
                  'factor_4_label', 'factor_4_score', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.risk_level = RiskAssessment.level_from_index(float(instance.risk_index))
        if commit:
            instance.save()
        return instance


# ── Sensor Readings ────────────────────────────────────────────────────
class SensorReadingForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = SensorReading
        fields = ['station_name', 'location', 'source', 'temperature', 'rainfall',
                  'humidity', 'wind_speed', 'wind_direction', 'pressure', 'recorded_at']
        widgets = {
            'recorded_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['recorded_at'].input_formats = ['%Y-%m-%dT%H:%M']


# ── GIS Layer & Site ──────────────────────────────────────────────────
class GisLayerForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = GisLayer
        fields = ['name', 'layer_type', 'color', 'is_visible', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'color': forms.TextInput(attrs={'type': 'color'}),
        }


class GisSiteForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = GisSite
        fields = ['layer', 'name', 'latitude', 'longitude',
                  'risk_level', 'address', 'capacity', 'notes', 'is_active']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


# ── Historical Weather ────────────────────────────────────────────────
class WeatherStationForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = WeatherStation
        fields = ['name', 'station_id', 'location', 'latitude',
                  'longitude', 'source', 'is_active']


class HistoricalWeatherForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = HistoricalWeather
        fields = ['station', 'recorded_date', 'condition',
                  'temp_max', 'temp_min', 'temp_avg',
                  'rainfall_mm', 'humidity_avg',
                  'wind_speed_max', 'wind_speed_avg', 'wind_direction',
                  'pressure_avg', 'uv_index', 'visibility_km', 'notes']
        widgets = {
            'recorded_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
