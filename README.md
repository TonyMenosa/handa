# 🌩️ HANDA WDDSS — Django Edition

**Weather & Disaster Decision Support System** — full-stack Django rebuild of the original Laravel project, including authentication, CRUD modules, and an integrated AI risk-prediction engine.

---

## 📋 Project Requirements Checklist

| Requirement | Status | Where |
|---|---|---|
| User authentication (login, logout, registration) | ✅ | `accounts` app |
| CRUD functionality | ✅ | `core` app — 6 models, full CRUD each |
| Responsive, user-friendly interface | ✅ | `templates/base.html` — sidebar layout, mobile breakpoint |
| Backend structure (Django best practices) | ✅ | Apps separated by concern: `accounts`, `core`, `ai_engine` |
| AI component (ML classification + NLP text generation) | ✅ | `ai_engine` app — see below |
| AI wrapper (local model + optional external API) | ✅ | `ai_engine/services.py` |
| Model selection / data / improvement explained | ✅ | See **AI Integration** section below |

---

## 🚀 Quick Start

```bash
cd handa_django
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_data          # optional demo data
python manage.py createsuperuser     # or use admin/Admin12345 if you ran the seed

python manage.py runserver
```

Visit:
- `http://127.0.0.1:8000/accounts/login/` — Login
- `http://127.0.0.1:8000/accounts/register/` — Register
- `http://127.0.0.1:8000/` — Dashboard (after login)
- `http://127.0.0.1:8000/ai/` — AI Decision Support
- `http://127.0.0.1:8000/admin/` — Django Admin

Default seeded superuser: **admin / Admin12345**

---

## 🗂️ Project Structure

```
handa_django/
├── handa/                  # Project settings & root URLconf
│   ├── settings.py
│   └── urls.py
│
├── accounts/               # Authentication app
│   ├── models.py           # Custom User (role, status, department, phone)
│   ├── forms.py            # LoginForm, RegisterForm, ProfileForm
│   ├── views.py            # login/register/logout/profile
│   └── urls.py
│
├── core/                    # Main CRUD modules
│   ├── models.py           # Incident, SensorReading, RiskAssessment,
│   │                        # EmergencyAlert, RescueUnit, InventoryItem
│   ├── forms.py
│   ├── views.py            # Dashboard + full CRUD for all 6 models
│   ├── urls.py
│   └── management/commands/seed_data.py
│
├── ai_engine/               # ⭐ AI wrapper app
│   ├── models.py           # AIPrediction, AIRecommendation (audit log)
│   ├── services.py         # ⭐ The AI wrapper itself
│   ├── forms.py
│   ├── views.py            # dashboard + REST API endpoint
│   └── urls.py
│
└── templates/
    ├── base.html            # Sidebar layout, design system
    ├── accounts/
    ├── dashboard/
    ├── core/{incidents,alerts,rescue,inventory,risk,sensors}/
    └── ai_engine/
```

---

## 🔐 Authentication

Custom `User` model (`accounts.User`) extends Django's `AbstractUser` with:
- `role` — admin / operator / responder / viewer
- `status` — active / inactive / suspended
- `department`, `phone`

Flows implemented:
- **Login** — `accounts/login/` (username or email + password)
- **Register** — `accounts/register/` (self-service signup, defaults to `viewer` role)
- **Logout** — POST to `accounts/logout/`
- **Profile** — `accounts/profile/` (edit name, email, department, phone)

All `core` and `ai_engine` views are protected with `@login_required`.

---

## 📦 CRUD Modules (core app)

| Model | List | Create | Edit | Delete | Detail |
|---|---|---|---|---|---|
| **Incident** | `/incidents/` | ✅ | ✅ | ✅ | ✅ |
| **EmergencyAlert** | `/alerts/` | ✅ | ✅ | ✅ | ✅ |
| **RescueUnit** | `/rescue/` | ✅ | ✅ | ✅ | — |
| **InventoryItem** | `/inventory/` | ✅ | ✅ | ✅ | — |
| **RiskAssessment** | `/risk/` | ✅ | ✅ | ✅ | ✅ |
| **SensorReading** | `/sensors/` | ✅ | ✅ | ✅ | — |

Each module includes search/filter on its list page, pagination where relevant, and is fully wired into the sidebar navigation.

---

## 🤖 AI Integration

### What was built

The `ai_engine` app implements **two AI capabilities** behind a single service-layer wrapper (`ai_engine/services.py`):

1. **`RiskPredictionModel`** — a **logistic regression classifier** (ML / classification — locally trained, no external API needed)
2. **`AlertRecommendationService`** — a **text generation** component (NLP) that drafts human-readable recommendations and emergency alert messages, with an optional OpenAI backend

Both are exposed to the rest of the app via:
- A web UI at `/ai/` (form → prediction → recommendation → "create alert from this")
- A JSON REST endpoint at `POST /ai/api/predict/` for integration with other clients (mobile apps, future Vue SPA, etc.)

Every prediction + recommendation is saved to `AIPrediction` / `AIRecommendation` for **audit trail** — operators can review what the AI suggested and when.

---

### Model Selection

We chose **logistic regression** for the risk classifier because:

- **Bounded output matches the domain.** Risk index is naturally 0–1; logistic regression's sigmoid output maps directly to this without post-processing.
- **Real-time performance.** Pure-Python implementation runs in microseconds — suitable for processing readings from many stations every few minutes without a GPU or heavy ML runtime.
- **Interpretability.** Each input feature (rainfall, wind, humidity, elevation, soil saturation) has an explicit learned weight. The dashboard shows a **feature contribution breakdown** so operators can see *why* a location was flagged — critical for a government system where decisions must be explainable/auditable.
- **Cheap to retrain.** As more `SensorReading` + `RiskAssessment` records accumulate, the weights in `RiskPredictionModel.WEIGHTS` can be refit with simple gradient descent — no infrastructure changes required.

For the **recommendation/alert text generator**, we used a **rule-based template engine** as the default (always works, zero cost, deterministic), with an **optional OpenAI GPT-4o-mini backend** for more natural phrasing. The wrapper (`AlertRecommendationService.generate()`) automatically falls back to the local templates if the API key is missing or the API call fails — so the system never breaks due to an external dependency.

---

### Data Used

- **Training basis (offline-fit weights):** synthetic feature combinations derived from the patterns already present in `RiskAssessment` and `SensorReading` — i.e., known Philippine high-risk locations (Marikina, Pasig, Cagayan Valley, Cebu coast, Benguet) mapped to their historically observed risk levels.
- **Runtime inputs:** live values entered via the AI Decision Support form (or POSTed via the API) — rainfall (mm/24h), wind speed (km/h), humidity (%), elevation (m), soil saturation (%).
- **Production data path:** in a deployed system, these inputs would come directly from `SensorReading` records (populated by PAGASA/weather-station feeds) rather than manual entry, and the model weights would be periodically retrained against `RiskAssessment` outcomes confirmed by operators.

---

### How This Improves System Functionality

1. **Closes the sensor → decision → action loop.** Raw numbers (e.g. "85mm rainfall, 90% soil saturation") are automatically converted into an actionable `risk_level` (Low/Moderate/High/Very High) — operators no longer manually interpret raw sensor charts.
2. **Drafts the alert for the operator.** The recommendation service produces a ready-to-edit `EmergencyAlert` title + message, which links directly to the "New Alert" form — reducing the time from "risk detected" to "alert sent."
3. **Confidence-based triage.** Each prediction includes a confidence score (50–99%), letting operators prioritize high-confidence Very-High predictions over borderline cases.
4. **Explainability for accountability.** The feature-contribution bars show exactly which inputs drove the prediction — important when a government agency needs to justify an evacuation order.
5. **Extensible without breaking the UI.** Swapping `AI_PROVIDER=local` → `AI_PROVIDER=openai` (with an API key) upgrades the alert wording to LLM-generated text with zero template/view changes, thanks to the wrapper pattern.

---

### REST API Example

```bash
curl -X POST http://127.0.0.1:8000/ai/api/predict/ \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Marikina City",
    "hazard_type": "flood",
    "rainfall_mm": 85.5,
    "wind_speed_kmh": 40,
    "humidity_pct": 88,
    "elevation_m": 12,
    "soil_saturation_pct": 75
  }'
```

Response:
```json
{
  "success": true,
  "prediction": {
    "risk_index": 0.82,
    "risk_level": "Very High",
    "confidence": 81.8,
    "contributions": { "rainfall_mm": 1.9, "wind_speed_kmh": 0.44, ... }
  },
  "recommendation": {
    "recommendation_text": "AI Risk Assessment for Marikina City: ...",
    "alert_title": "Flood Very High Alert – Marikina City",
    "alert_message": "Flood risk in Marikina City has been assessed as Very High.\n...",
    "priority": "critical"
  }
}
```

---

## 🎨 Design System

Matches the original Laravel UI: navy gradient sidebar (`#0f1b33` → `#1e2e55`), blue accent (`#1a73e8`), Sora + DM Sans fonts, card-based layout with soft shadows. Sidebar collapses to icon-only on screens under 900px.

---

## ⚙️ Configuration

| Env Var | Default | Purpose |
|---|---|---|
| `USE_SQLITE` | `true` | Set `false` + provide `DB_*` vars for MySQL |
| `DB_NAME/USER/PASSWORD/HOST/PORT` | — | MySQL connection (if `USE_SQLITE=false`) |
| `AI_PROVIDER` | `local` | `local` (rule-based) or `openai` (GPT-4o-mini) |
| `OPENAI_API_KEY` | — | Required only if `AI_PROVIDER=openai` |

---

## 🔄 Migration Notes (from Laravel)

| Laravel | Django |
|---|---|
| Eloquent models + migrations | Django models + `makemigrations`/`migrate` |
| Blade views | Django templates (`{% extends %}`, `{% block %}`) |
| Controllers | Views (function-based) |
| `routes/web.php` | `urls.py` per app + root `handa/urls.py` |
| Seeders | `python manage.py seed_data` |
| Laravel Socialite (Google OAuth) | Not yet ported — can be added via `django-allauth` |
| `WeatherApiKey` (encrypted API keys) | Not yet ported — would use Django's `cryptography` + a `SystemSetting`-style model |
# handa
# handa
