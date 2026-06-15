from django.contrib import admin
from .models import AIPrediction, AIRecommendation


class AIRecommendationInline(admin.TabularInline):
    model = AIRecommendation
    extra = 0
    readonly_fields = ['recommendation_text', 'priority', 'created_at']


@admin.register(AIPrediction)
class AIPredictionAdmin(admin.ModelAdmin):
    list_display = ['location', 'hazard_type', 'predicted_risk_index', 'predicted_risk_level', 'confidence', 'created_at']
    list_filter = ['hazard_type', 'predicted_risk_level']
    search_fields = ['location']
    inlines = [AIRecommendationInline]
