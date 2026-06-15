from django import forms
from .models import AIPrediction


class RiskPredictionForm(forms.Form):
    """Input form for running an AI risk prediction."""

    location = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Marikina City'})
    )
    hazard_type = forms.ChoiceField(
        choices=AIPrediction.HAZARD_CHOICES,
        widget=forms.Select(attrs={'class': 'form-input form-select'})
    )
    rainfall_mm = forms.DecimalField(
        label='Rainfall (last 24h, mm)', min_value=0, max_value=1000,
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1', 'placeholder': 'e.g. 85.5'})
    )
    wind_speed_kmh = forms.DecimalField(
        label='Wind Speed (km/h)', min_value=0, max_value=300,
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1', 'placeholder': 'e.g. 65'})
    )
    humidity_pct = forms.IntegerField(
        label='Humidity (%)', min_value=0, max_value=100,
        widget=forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'e.g. 88'})
    )
    elevation_m = forms.DecimalField(
        label='Elevation (meters)', min_value=0, max_value=3000, initial=10,
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1', 'placeholder': 'e.g. 12'})
    )
    soil_saturation_pct = forms.IntegerField(
        label='Soil Saturation (%)', min_value=0, max_value=100, initial=50,
        widget=forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'e.g. 72'})
    )
