from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json

from .forms import RiskPredictionForm
from .models import AIPrediction, AIRecommendation
from .services import run_risk_assessment, RiskFeatures


@login_required
def ai_dashboard(request):
    """AI Decision Support page: run new predictions + view history."""
    form = RiskPredictionForm()
    result = None

    if request.method == 'POST':
        form = RiskPredictionForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            features = RiskFeatures(
                rainfall_mm=float(cd['rainfall_mm']),
                wind_speed_kmh=float(cd['wind_speed_kmh']),
                humidity_pct=float(cd['humidity_pct']),
                elevation_m=float(cd['elevation_m']),
                soil_saturation_pct=float(cd['soil_saturation_pct']),
            )

            result = run_risk_assessment(
                location=cd['location'],
                hazard_type=cd['hazard_type'],
                features=features,
                ai_provider=settings.AI_PROVIDER,
                openai_api_key=settings.OPENAI_API_KEY,
            )

            # Persist prediction
            prediction = AIPrediction.objects.create(
                location=cd['location'],
                hazard_type=cd['hazard_type'],
                rainfall_mm=cd['rainfall_mm'],
                wind_speed_kmh=cd['wind_speed_kmh'],
                humidity_pct=cd['humidity_pct'],
                elevation_m=cd['elevation_m'],
                soil_saturation_pct=cd['soil_saturation_pct'],
                predicted_risk_index=result['prediction']['risk_index'],
                predicted_risk_level=result['prediction']['risk_level'],
                confidence=result['prediction']['confidence'],
                created_by=request.user,
            )

            AIRecommendation.objects.create(
                prediction=prediction,
                recommendation_text=result['recommendation']['recommendation_text'],
                priority=result['recommendation']['priority'],
            )

            messages.success(request, 'AI risk assessment completed.')

    history = AIPrediction.objects.select_related('created_by').prefetch_related('recommendations')[:10]

    return render(request, 'ai_engine/dashboard.html', {
        'form': form,
        'result': result,
        'history': history,
        'ai_provider': settings.AI_PROVIDER,
    })


@login_required
def prediction_detail(request, pk):
    prediction = get_object_or_404(
        AIPrediction.objects.prefetch_related('recommendations'), pk=pk
    )
    return render(request, 'ai_engine/detail.html', {'prediction': prediction})


# ── REST-style JSON endpoint (the "exposed via API" requirement) ────────
@csrf_exempt
@require_POST
def api_predict(request):
    """
    POST /ai/api/predict/
    Body (JSON): {
        "location": "Marikina City",
        "hazard_type": "flood",
        "rainfall_mm": 85.5,
        "wind_speed_kmh": 40,
        "humidity_pct": 88,
        "elevation_m": 12,
        "soil_saturation_pct": 75
    }

    Returns the model's prediction + AI-generated recommendation as JSON,
    without saving to the database. Useful for integration with other
    services (e.g. a future Vue.js SPA or mobile app).
    """
    try:
        data = json.loads(request.body)
        features = RiskFeatures(
            rainfall_mm=float(data['rainfall_mm']),
            wind_speed_kmh=float(data['wind_speed_kmh']),
            humidity_pct=float(data['humidity_pct']),
            elevation_m=float(data.get('elevation_m', 0)),
            soil_saturation_pct=float(data.get('soil_saturation_pct', 0)),
        )

        result = run_risk_assessment(
            location=data.get('location', 'Unknown'),
            hazard_type=data.get('hazard_type', 'flood'),
            features=features,
            ai_provider=settings.AI_PROVIDER,
            openai_api_key=settings.OPENAI_API_KEY,
        )

        return JsonResponse({'success': True, **result})

    except (KeyError, ValueError, json.JSONDecodeError) as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
