from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from core.models import Incident, EmergencyAlert, RescueUnit, InventoryItem, RiskAssessment, SensorReading


class Command(BaseCommand):
    help = 'Seed demo data for HANDA WDDSS'

    def handle(self, *args, **options):
        now = timezone.now()

        # ── Incidents ──
        incidents = [
            ('Marikina River Overflow', 'flood', 'ongoing', 'Marikina City', now - timedelta(hours=3), 45, 3,
             'Heavy rainfall caused the Marikina River to exceed critical level.'),
            ('Landslide along Kennon Road', 'landslide', 'warning', 'Benguet', now - timedelta(hours=8), 0, 1,
             'Soil saturation triggered a partial road blockage.'),
            ('Typhoon Storm Surge - Cebu Coast', 'storm', 'resolved', 'Cebu City', now - timedelta(days=2), 120, 5,
             'Storm surge affected coastal barangays; situation now stable.'),
            ('Flash Flood - Cagayan Valley', 'flood', 'ongoing', 'Tuguegarao, Cagayan', now - timedelta(hours=1), 30, 2,
             'Continuous rainfall caused rapid river rise in low-lying areas.'),
        ]
        for title, type_, status, loc, occ, rescued, evac, desc in incidents:
            Incident.objects.get_or_create(title=title, defaults=dict(
                type=type_, status=status, location=loc, occurred_at=occ,
                rescued_count=rescued, evacuation_centers=evac, description=desc, reported_by='Field Team Alpha'
            ))

        # ── Sensor Readings ──
        stations = [
            ('Marikina Station 1', 'Marikina City', 28.5, 85.2, 88, 35.0),
            ('Pasig Station 2', 'Pasig City', 29.1, 42.0, 80, 22.5),
            ('Cebu Station 3', 'Cebu City', 30.2, 12.0, 75, 65.0),
            ('Cagayan Station 4', 'Tuguegarao', 27.8, 95.5, 90, 30.0),
        ]
        for name, loc, temp, rain, hum, wind in stations:
            SensorReading.objects.get_or_create(
                station_name=name, recorded_at=now - timedelta(minutes=15),
                defaults=dict(location=loc, source='station', temperature=temp,
                               rainfall=rain, humidity=hum, wind_speed=wind, pressure=1008.5)
            )

        # ── Risk Assessments ──
        risks = [
            ('Marikina City', 'flood', 0.82, 'Rainfall', 0.42, 'Soil Saturation', 0.31, 'River Level', 0.55, 'Elevation', 0.12),
            ('Pasig City', 'flood', 0.58, 'Rainfall', 0.30, 'Soil Saturation', 0.22, 'River Level', 0.35, 'Elevation', 0.20),
            ('Benguet', 'landslide', 0.71, 'Soil Saturation', 0.48, 'Slope Angle', 0.40, 'Rainfall', 0.33, 'Elevation', 0.10),
            ('Cebu City', 'storm', 0.35, 'Wind Speed', 0.25, 'Rainfall', 0.18, 'Storm Surge', 0.20, 'Elevation', 0.08),
        ]
        for loc, hazard, idx, f1, s1, f2, s2, f3, s3, f4, s4 in risks:
            RiskAssessment.objects.get_or_create(
                location=loc, hazard_type=hazard,
                defaults=dict(
                    risk_index=idx, risk_level=RiskAssessment.level_from_index(idx),
                    factor_1_label=f1, factor_1_score=s1,
                    factor_2_label=f2, factor_2_score=s2,
                    factor_3_label=f3, factor_3_score=s3,
                    factor_4_label=f4, factor_4_score=s4,
                    model_version='AI v2.1 (seed)',
                )
            )

        # ── Emergency Alerts ──
        alerts = [
            ('Heavy Rainfall Warning - Marikina', 'Heavy rainfall expected in your area.\nPossible flooding in low-lying areas.\nStay alert and follow safety instructions.',
             'warning', ['sms', 'email', 'push', 'siren'], 'active', now - timedelta(hours=1), now + timedelta(hours=11), 'Marikina City, Pasig'),
            ('Landslide Advisory - Benguet', 'Soil saturation levels are elevated along Kennon Road.\nMotorists advised to take alternate routes.',
             'advisory', ['sms', 'social_media'], 'sent', now - timedelta(hours=10), None, 'Benguet'),
            ('Storm Surge Critical - Cebu Coast', 'Storm surge subsiding. Evacuees may begin returning to coastal areas with caution.',
             'critical', ['sms', 'email', 'push', 'siren', 'social_media'], 'expired', now - timedelta(days=2), now - timedelta(days=1), 'Cebu City coastal barangays'),
        ]
        for title, msg, level, channels, status, issued, expires, area in alerts:
            EmergencyAlert.objects.get_or_create(title=title, defaults=dict(
                message=msg, level=level, channels=channels, status=status,
                issued_at=issued, expires_at=expires, affected_area=area,
            ))

        # ── Rescue Units ──
        units = [
            ('Alpha-1', 'rescue_team', 8, 'deployed', 'Marikina Flood Zone', 14.6507, 121.1072, 12),
            ('Bravo-1', 'rescue_boat', 3, 'deployed', 'Marikina River', 14.6400, 121.1050, 8),
            ('Charlie-1', 'ambulance', 2, 'standby', 'QC Command HQ', 14.6520, 121.0455, None),
            ('Delta-1', 'helicopter', 4, 'available', None, None, None, None),
        ]
        for code, type_, pers, status, zone, lat, lng, eta in units:
            RescueUnit.objects.get_or_create(unit_code=code, defaults=dict(
                type=type_, personnel_count=pers, status=status, assigned_zone=zone,
                current_lat=lat, current_lng=lng, eta_minutes=eta,
            ))

        # ── Inventory ──
        items = [
            ('Rescue Boat', 'Water Equipment', 15, 12, 'units'),
            ('Life Vest', 'Safety Gear', 200, 150, 'pcs'),
            ('Medical Kit', 'Medical Supplies', 100, 85, 'kits'),
            ('Generator', 'Equipment', 30, 25, 'units'),
            ('Bottled Water (1L)', 'Food & Water', 5000, 3200, 'bottles'),
            ('Emergency Tent', 'Shelter', 80, 22, 'units'),
        ]
        for name, cat, total, avail, unit in items:
            InventoryItem.objects.get_or_create(name=name, defaults=dict(
                category=cat, total_quantity=total, available_quantity=avail, unit=unit
            ))

        self.stdout.write(self.style.SUCCESS('Seed data created successfully.'))

        # ── GIS Layers & Sites ──
        from core.models import GisLayer, GisSite

        gis_seeds = [
            # (layer_name, layer_type, color, sites)
            ('Risk Zones', 'risk_zone', '#ef5350', [
                ('Marikina High-Risk Zone',    14.6507, 121.1072, 'high'),
                ('Pasig River Flood Risk',     14.5760, 121.0855, 'high'),
                ('Cagayan Valley Risk Area',   17.6132, 121.7270, 'very_high'),
                ('Cebu Coastal Risk Zone',     10.3157, 123.8854, 'moderate'),
                ('Benguet Landslide Zone',     16.4023, 120.5960, 'high'),
            ]),
            ('Flood Zones', 'flood_zone', '#1a73e8', [
                ('Marikina River Floodplain',  14.6480, 121.1050, 'high'),
                ('Pasig River Overflow Zone',  14.5656, 121.0626, 'high'),
                ('Pampanga Delta',             14.8770, 120.7140, 'very_high'),
                ('Cagayan River Basin',        17.6000, 121.7500, 'very_high'),
            ]),
            ('Evacuation Centers', 'evacuation_center', '#22c55e', [
                ('Marikina Sports Center',     14.6507, 121.1020, None, 'Sta. Elena, Marikina City', 5000),
                ('Pasig City Sports Complex',  14.5756, 121.0789, None, 'Pasig City', 3000),
                ('QC Memorial Circle',         14.6507, 121.0487, None, 'Elliptical Rd, QC', 8000),
                ('Tacloban Convention Center', 11.2447, 124.9984, None, 'Tacloban City', 4500),
                ('Cebu Sports Center',         10.3116, 123.8871, None, 'N. Escario St, Cebu City', 6000),
            ]),
            ('Hospitals', 'hospital', '#f59e0b', [
                ('Philippine General Hospital',  14.5786, 120.9826, None, 'Taft Ave, Manila'),
                ('East Avenue Medical Center',   14.6488, 121.0444, None, 'East Ave, QC'),
                ('Marikina Valley Medical',      14.6466, 121.0988, None, 'Marikina City'),
                ('Vicente Sotto Memorial',       10.3061, 123.8935, None, 'Cebu City'),
            ]),
        ]

        for layer_name, ltype, color, sites in gis_seeds:
            layer, _ = GisLayer.objects.get_or_create(
                name=layer_name,
                defaults={'layer_type': ltype, 'color': color, 'is_visible': True}
            )
            for site_data in sites:
                name, lat, lng = site_data[0], site_data[1], site_data[2]
                risk  = site_data[3] if len(site_data) > 3 else None
                addr  = site_data[4] if len(site_data) > 4 else None
                cap   = site_data[5] if len(site_data) > 5 else None
                GisSite.objects.get_or_create(
                    layer=layer, name=name,
                    defaults={
                        'latitude': lat, 'longitude': lng,
                        'risk_level': risk, 'address': addr,
                        'capacity': cap, 'is_active': True,
                    }
                )

        # ── Weather Stations & Historical Records ──
        from core.models import WeatherStation, HistoricalWeather
        import datetime, random, decimal

        stations_seed = [
            ('PAGASA Manila Observatory', 'PAGASA-MNL-001', 'Manila City',        14.5832, 120.9822, 'PAGASA'),
            ('PAGASA Marikina Station',   'PAGASA-MRK-002', 'Marikina City',       14.6507, 121.1072, 'PAGASA'),
            ('PAGASA Cebu Station',       'PAGASA-CEB-003', 'Cebu City',           10.3157, 123.8854, 'PAGASA'),
            ('PAGASA Davao Station',      'PAGASA-DAV-004', 'Davao City',           7.1907, 125.4553, 'PAGASA'),
            ('OpenWeather Tuguegarao',    'OWM-TUG-005',    'Tuguegarao, Cagayan', 17.6132, 121.7270, 'OpenWeatherMap'),
        ]

        created_stations = []
        for name, sid, loc, lat, lng, src in stations_seed:
            st, _ = WeatherStation.objects.get_or_create(
                station_id=sid,
                defaults={'name': name, 'location': loc, 'latitude': lat,
                          'longitude': lng, 'source': src, 'is_active': True}
            )
            created_stations.append(st)

        # Generate 30 days of realistic historical data per station
        today = timezone.now().date()
        conditions = ['sunny','partly_cloudy','cloudy','rainy','stormy']
        cond_weights = [0.25, 0.25, 0.2, 0.2, 0.1]

        for station in created_stations:
            for days_ago in range(30, 0, -1):
                rec_date = today - datetime.timedelta(days=days_ago)
                if HistoricalWeather.objects.filter(station=station, recorded_date=rec_date).exists():
                    continue

                import random as _r
                cond = _r.choices(conditions, weights=cond_weights)[0]
                is_rainy = cond in ('rainy', 'stormy')
                base_temp = 28.0 if station.location in ('Manila City', 'Marikina City', 'Cebu City') else 26.0

                t_max  = round(base_temp + _r.uniform(0, 4),  1)
                t_min  = round(base_temp - _r.uniform(2, 6),  1)
                t_avg  = round((t_max + t_min) / 2,           1)
                rain   = round(_r.uniform(30, 95), 1) if is_rainy else round(_r.uniform(0, 8), 1)
                hum    = _r.randint(72, 92) if is_rainy else _r.randint(55, 78)
                wind_a = round(_r.uniform(8, 22 if cond == 'stormy' else 15), 1)
                wind_m = round(wind_a + _r.uniform(2, 10), 1)

                HistoricalWeather.objects.create(
                    station=station,
                    recorded_date=rec_date,
                    condition=cond,
                    temp_max=t_max, temp_min=t_min, temp_avg=t_avg,
                    rainfall_mm=rain,
                    humidity_avg=hum,
                    wind_speed_avg=wind_a, wind_speed_max=wind_m,
                    pressure_avg=round(_r.uniform(1005, 1015), 1),
                    uv_index=_r.randint(1, 11),
                    visibility_km=round(_r.uniform(4 if is_rainy else 8, 12 if is_rainy else 20), 1),
                )

        count_records = HistoricalWeather.objects.count()
        count_sites   = GisSite.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f'Seeded {count_sites} GIS sites and {count_records} historical weather records.'
        ))
