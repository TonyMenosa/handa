from django.db import models
from django.conf import settings
from django.urls import reverse


# ═══════════════════════════════════════════════════════════════════════
#  INCIDENT MONITORING
# ═══════════════════════════════════════════════════════════════════════
class Incident(models.Model):
    TYPE_CHOICES = [
        ('flood', 'Flood'),
        ('landslide', 'Landslide'),
        ('storm', 'Storm'),
        ('others', 'Others'),
    ]
    STATUS_CHOICES = [
        ('ongoing', 'Ongoing'),
        ('resolved', 'Resolved'),
        ('warning', 'Warning'),
    ]

    title = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='others')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ongoing')
    location = models.CharField(max_length=150)
    occurred_at = models.DateTimeField()
    rescued_count = models.PositiveIntegerField(default=0)
    evacuation_centers = models.PositiveSmallIntegerField(default=0)
    description = models.TextField(blank=True, null=True)
    reported_by = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-occurred_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('core:incident_detail', args=[self.pk])

    @property
    def badge_class(self):
        return {'ongoing': 'badge-ongoing', 'resolved': 'badge-resolved',
                'warning': 'badge-warning'}.get(self.status, 'badge-ongoing')


# ═══════════════════════════════════════════════════════════════════════
#  SENSOR READINGS (Weather Data Collection)
# ═══════════════════════════════════════════════════════════════════════
class SensorReading(models.Model):
    SOURCE_CHOICES = [
        ('station', 'Station'),
        ('satellite', 'Satellite'),
        ('manual', 'Manual'),
    ]

    station_name = models.CharField(max_length=80)
    location = models.CharField(max_length=100)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='station')
    temperature = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    rainfall = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    humidity = models.PositiveSmallIntegerField(null=True, blank=True)
    wind_speed = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    wind_direction = models.PositiveSmallIntegerField(null=True, blank=True)
    pressure = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    recorded_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-recorded_at']
        indexes = [models.Index(fields=['station_name', 'recorded_at'])]

    def __str__(self):
        return f'{self.station_name} @ {self.recorded_at:%Y-%m-%d %H:%M}'


# ═══════════════════════════════════════════════════════════════════════
#  RISK ASSESSMENTS
# ═══════════════════════════════════════════════════════════════════════
class RiskAssessment(models.Model):
    HAZARD_CHOICES = [
        ('flood', 'Flood'),
        ('landslide', 'Landslide'),
        ('storm', 'Storm / Typhoon'),
        ('earthquake', 'Earthquake'),
        ('tsunami', 'Tsunami'),
    ]
    LEVEL_CHOICES = [
        ('Low', 'Low'),
        ('Moderate', 'Moderate'),
        ('High', 'High'),
        ('Very High', 'Very High'),
    ]

    location = models.CharField(max_length=100)
    hazard_type = models.CharField(max_length=20, choices=HAZARD_CHOICES)
    risk_level = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    risk_index = models.DecimalField(max_digits=4, decimal_places=2)

    factor_1_label = models.CharField(max_length=80, blank=True, null=True)
    factor_1_score = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    factor_2_label = models.CharField(max_length=80, blank=True, null=True)
    factor_2_score = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    factor_3_label = models.CharField(max_length=80, blank=True, null=True)
    factor_3_score = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    factor_4_label = models.CharField(max_length=80, blank=True, null=True)
    factor_4_score = models.DecimalField(max_digits=4, decimal_places=2, default=0)

    assessed_at = models.DateTimeField(auto_now_add=True)
    model_version = models.CharField(max_length=20, default='AI v2.1')
    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-assessed_at']
        indexes = [models.Index(fields=['location', 'hazard_type'])]

    def __str__(self):
        return f'{self.location} – {self.hazard_type} ({self.risk_level})'

    @staticmethod
    def level_from_index(index: float) -> str:
        if index >= 0.75:
            return 'Very High'
        if index >= 0.60:
            return 'High'
        if index >= 0.40:
            return 'Moderate'
        return 'Low'

    @property
    def risk_level_class(self):
        return {'Very High': 'very-high', 'High': 'high',
                'Moderate': 'moderate', 'Low': 'low'}.get(self.risk_level, 'low')

    @property
    def factors(self):
        return [
            {'label': self.factor_1_label, 'score': float(self.factor_1_score)},
            {'label': self.factor_2_label, 'score': float(self.factor_2_score)},
            {'label': self.factor_3_label, 'score': float(self.factor_3_score)},
            {'label': self.factor_4_label, 'score': float(self.factor_4_score)},
        ]


# ═══════════════════════════════════════════════════════════════════════
#  EMERGENCY ALERTS
# ═══════════════════════════════════════════════════════════════════════
class EmergencyAlert(models.Model):
    LEVEL_CHOICES = [
        ('advisory', 'Advisory'),
        ('watch', 'Watch'),
        ('warning', 'Warning'),
        ('critical', 'Critical'),
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('sent', 'Sent'),
        ('draft', 'Draft'),
        ('expired', 'Expired'),
    ]
    CHANNEL_CHOICES = [
        ('sms', 'SMS'),
        ('email', 'Email'),
        ('push', 'Push Notification'),
        ('siren', 'Siren'),
        ('social_media', 'Social Media'),
    ]

    title = models.CharField(max_length=200)
    message = models.TextField()
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='warning')
    channels = models.JSONField(default=list, blank=True)   # ["sms","email",...]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    issued_at = models.DateTimeField()
    expires_at = models.DateTimeField(blank=True, null=True)
    affected_area = models.CharField(max_length=200, blank=True, null=True)
    sent_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                 null=True, blank=True, related_name='alerts_sent')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-issued_at']
        indexes = [models.Index(fields=['status', 'issued_at']), models.Index(fields=['level'])]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('core:alert_detail', args=[self.pk])

    @property
    def is_expired(self):
        from django.utils import timezone
        return bool(self.expires_at and self.expires_at < timezone.now())


# ═══════════════════════════════════════════════════════════════════════
#  RESCUE UNITS
# ═══════════════════════════════════════════════════════════════════════
class RescueUnit(models.Model):
    TYPE_CHOICES = [
        ('rescue_team', 'Rescue Team'),
        ('rescue_boat', 'Rescue Boat'),
        ('ambulance', 'Ambulance'),
        ('helicopter', 'Helicopter'),
    ]
    STATUS_CHOICES = [
        ('deployed', 'Deployed'),
        ('standby', 'Standby'),
        ('available', 'Available'),
    ]

    unit_code = models.CharField(max_length=30, unique=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='rescue_team')
    personnel_count = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    assigned_zone = models.CharField(max_length=120, blank=True, null=True)
    current_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    eta_minutes = models.PositiveSmallIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['unit_code']
        indexes = [models.Index(fields=['status', 'type'])]

    def __str__(self):
        return self.unit_code

    @property
    def status_class(self):
        return self.status


# ═══════════════════════════════════════════════════════════════════════
#  RESOURCE INVENTORY
# ═══════════════════════════════════════════════════════════════════════
class InventoryItem(models.Model):
    CATEGORY_CHOICES = [
        ('Water Equipment', 'Water Equipment'),
        ('Safety Gear', 'Safety Gear'),
        ('Medical Supplies', 'Medical Supplies'),
        ('Equipment', 'Equipment'),
        ('Food & Water', 'Food & Water'),
        ('Shelter', 'Shelter'),
    ]

    name = models.CharField(max_length=120)
    category = models.CharField(max_length=60, choices=CATEGORY_CHOICES)
    total_quantity = models.PositiveIntegerField(default=0)
    available_quantity = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=30, default='pcs')
    location = models.CharField(max_length=120, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def status(self):
        if self.total_quantity == 0:
            return 'unknown'
        ratio = self.available_quantity / self.total_quantity
        if ratio >= 0.5:
            return 'Good'
        if ratio >= 0.2:
            return 'Low'
        return 'Critical'

    @property
    def status_class(self):
        return {'Good': 'good', 'Low': 'low', 'Critical': 'critical'}.get(self.status, 'good')

    @property
    def used_quantity(self):
        return self.total_quantity - self.available_quantity


# ═══════════════════════════════════════════════════════════════════════
#  GIS LAYERS & SITES
# ═══════════════════════════════════════════════════════════════════════
class GisLayer(models.Model):
    LAYER_TYPE_CHOICES = [
        ('risk_zone',         'Risk Zone'),
        ('flood_zone',        'Flood Zone'),
        ('evacuation_center', 'Evacuation Center'),
        ('hospital',          'Hospital'),
        ('road',              'Road'),
        ('river',             'River'),
        ('barangay',          'Barangay'),
    ]
    name        = models.CharField(max_length=120)
    layer_type  = models.CharField(max_length=30, choices=LAYER_TYPE_CHOICES)
    color       = models.CharField(max_length=20, default='#1a73e8')
    is_visible  = models.BooleanField(default=True)
    description = models.TextField(blank=True, null=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['layer_type', 'name']

    def __str__(self):
        return f'{self.get_layer_type_display()} — {self.name}'


class GisSite(models.Model):
    RISK_LEVEL_CHOICES = [
        ('low',       'Low'),
        ('moderate',  'Moderate'),
        ('high',      'High'),
        ('very_high', 'Very High'),
    ]

    layer       = models.ForeignKey(GisLayer, on_delete=models.CASCADE, related_name='sites')
    name        = models.CharField(max_length=120)
    latitude    = models.DecimalField(max_digits=10, decimal_places=7)
    longitude   = models.DecimalField(max_digits=10, decimal_places=7)
    risk_level  = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES, blank=True, null=True)
    address     = models.CharField(max_length=200, blank=True, null=True)
    capacity    = models.PositiveIntegerField(blank=True, null=True)
    notes       = models.TextField(blank=True, null=True)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.layer.get_layer_type_display()})'

    @property
    def risk_color(self):
        return {
            'low': '#22c55e', 'moderate': '#f59e0b',
            'high': '#ef5350', 'very_high': '#b71c1c',
        }.get(self.risk_level, '#1a73e8')


# ═══════════════════════════════════════════════════════════════════════
#  HISTORICAL WEATHER DATA
# ═══════════════════════════════════════════════════════════════════════
class WeatherStation(models.Model):
    SOURCE_CHOICES = [
        ('PAGASA',           'PAGASA'),
        ('OpenWeatherMap',   'OpenWeatherMap'),
        ('WeatherAPI',       'WeatherAPI.com'),
        ('Tomorrow.io',      'Tomorrow.io'),
        ('NOAA',             'NOAA / NWS'),
        ('Manual',           'Manual Entry'),
    ]

    name       = models.CharField(max_length=100)
    station_id = models.CharField(max_length=40, unique=True)
    location   = models.CharField(max_length=120)
    latitude   = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude  = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    source     = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='PAGASA')
    is_active  = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.source})'


class HistoricalWeather(models.Model):
    CONDITION_CHOICES = [
        ('sunny',       'Sunny'),
        ('cloudy',      'Cloudy'),
        ('rainy',       'Rainy'),
        ('stormy',      'Stormy'),
        ('typhoon',     'Typhoon'),
        ('flood',       'Flood Warning'),
        ('partly_cloudy','Partly Cloudy'),
    ]

    station         = models.ForeignKey(WeatherStation, on_delete=models.CASCADE,
                                         related_name='records')
    recorded_date   = models.DateField()
    condition       = models.CharField(max_length=20, choices=CONDITION_CHOICES,
                                        blank=True, null=True)
    temp_max        = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temp_min        = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temp_avg        = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    rainfall_mm     = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    humidity_avg    = models.PositiveSmallIntegerField(null=True, blank=True)
    wind_speed_max  = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    wind_speed_avg  = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    wind_direction  = models.PositiveSmallIntegerField(null=True, blank=True)
    pressure_avg    = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    uv_index        = models.PositiveSmallIntegerField(null=True, blank=True)
    visibility_km   = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    notes           = models.TextField(blank=True, null=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering  = ['-recorded_date']
        unique_together = [['station', 'recorded_date']]
        indexes   = [
            models.Index(fields=['station', 'recorded_date']),
            models.Index(fields=['recorded_date']),
        ]

    def __str__(self):
        return f'{self.station.name} — {self.recorded_date}'

    @property
    def condition_icon(self):
        return {
            'sunny': '☀️', 'cloudy': '☁️', 'rainy': '🌧️',
            'stormy': '⛈️', 'typhoon': '🌀', 'flood': '🌊',
            'partly_cloudy': '⛅',
        }.get(self.condition, '🌡️')
