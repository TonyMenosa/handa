from django.db import models
from django.conf import settings


class AIPrediction(models.Model):
    """
    Stores the output of every AI risk prediction run, so results
    are auditable and can be reviewed/overridden by an operator.
    """

    HAZARD_CHOICES = [
        ('flood', 'Flood'),
        ('landslide', 'Landslide'),
        ('storm', 'Storm / Typhoon'),
    ]

    location = models.CharField(max_length=100)
    hazard_type = models.CharField(max_length=20, choices=HAZARD_CHOICES)

    # Input features used for this prediction (stored for auditability)
    rainfall_mm = models.DecimalField(max_digits=6, decimal_places=2)
    wind_speed_kmh = models.DecimalField(max_digits=5, decimal_places=2)
    humidity_pct = models.PositiveSmallIntegerField()
    elevation_m = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    soil_saturation_pct = models.PositiveSmallIntegerField(default=0)

    # Model output
    predicted_risk_index = models.DecimalField(max_digits=4, decimal_places=2)
    predicted_risk_level = models.CharField(max_length=20)
    confidence = models.DecimalField(max_digits=5, decimal_places=2)  # 0-100

    model_name = models.CharField(max_length=60, default='HANDA-RiskNet v1 (Logistic)')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                    null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.location} – {self.hazard_type} → {self.predicted_risk_level} ({self.confidence}%)'


class AIRecommendation(models.Model):
    """
    AI-generated text recommendations (alert wording / response actions),
    linked to the prediction that triggered them.
    """
    prediction = models.ForeignKey(AIPrediction, on_delete=models.CASCADE,
                                    related_name='recommendations')
    recommendation_text = models.TextField()
    priority = models.CharField(max_length=20, choices=[
        ('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical'),
    ])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.priority.upper()}: {self.recommendation_text[:60]}'
