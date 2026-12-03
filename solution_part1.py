#!/usr/bin/env python3
"""
RouteSure Complete Solution - Part 1: Data Loading & Feature Engineering
Steps 1-9: Framing, EDA, Target Definition, Feature Engineering
"""
import warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
from pathlib import Path

pd.set_option('display.max_columns', 100)
np.random.seed(42)
DATA_DIR = Path('data')

print("="*80)
print("ROUTESURE SOLUTION PART 1: DATA & FEATURES")
print("="*80)

# Load data
print("\nLoading data...")
consignments = pd.read_csv(DATA_DIR/'consignments.csv', 
    parse_dates=['booking_at','promise_deadline_at','contact_verified_at'])
delivery_outcomes = pd.read_csv(DATA_DIR/'delivery_outcomes.csv',
    parse_dates=['delivered_at','case_closed_at'])
dispatch_runs = pd.read_csv(DATA_DIR/'dispatch_runs.csv',
    parse_dates=['plan_created_at','loading_started_at',
                 'planned_departure_at','actual_departure_at'])
dispatch_stops = pd.read_csv(DATA_DIR/'dispatch_stops.csv',
    parse_dates=['planned_arrival_at'])
drivers = pd.read_csv(DATA_DIR/'drivers.csv', parse_dates=['joined_on'])
vehicles = pd.read_csv(DATA_DIR/'vehicles.csv', parse_dates=['commissioned_on'])
zones = pd.read_csv(DATA_DIR/'zones.csv')
parcels = pd.read_csv(DATA_DIR/'parcels.csv')
forecast = pd.read_csv(DATA_DIR/'forecast_updates.csv',
    parse_dates=['forecast_issued_at'])

print(f"✅ Loaded {len(consignments):,} consignments")

# Build base dataset
print("\nBuilding base dataset...")
df = consignments.merge(
    dispatch_runs[['route_id','depot_id','driver_id','vehicle_id',
                   'actual_departure_at','planned_departure_at',
                   'planned_stops','planned_distance_km',
                   'planned_duration_minutes']],
    on='route_id', how='left'
).merge(
    dispatch_stops[['consignment_id','planned_stop_number',
                    'planned_arrival_at','planned_service_minutes',
                    'building_access_type','geo_quality_score']],
    on='consignment_id', how='left'
).merge(
    delivery_outcomes[['consignment_id','final_status','delivered_at']],
    on='consignment_id', how='left'
)

# Define target
df['promise_missed'] = (
    (df['final_status'] != 'DELIVERED') |
    (df['delivered_at'] > df['promise_deadline_at'])
).astype(int)

print(f"✅ Dataset: {len(df):,} rows")
print(f"   Target: {df['promise_missed'].sum():,} missed "
      f"({100*df['promise_missed'].mean():.2f}%)")

# Feature engineering
print("\nEngineering 18 features...")

# Route workload
df['departure_delay_min'] = (df['actual_departure_at'] - 
    df['planned_departure_at']).dt.total_seconds()/60
df['stops_per_km'] = df['planned_stops']/df['planned_distance_km'].clip(lower=0.1)

# Stop characteristics
df['stop_position_pct'] = df['planned_stop_number']/df['planned_stops']
df['buffer_time_min'] = (df['promise_deadline_at'] - 
    df['planned_arrival_at']).dt.total_seconds()/60
df['is_late_stop'] = (df['stop_position_pct']>0.6).astype(int)

# Location difficulty
df['geo_quality_low'] = (df['geo_quality_score']<60).astype(int)
df['building_difficult'] = df['building_access_type'].isin(
    ['Restricted','High-rise']).astype(int)
df = df.merge(zones[['zone_id','zone_type','typical_access_score',
              'avg_road_distance_km']], left_on='recipient_zone_id',
              right_on='zone_id', how='left')

# Service attributes
df['is_premium'] = df['service_tier'].isin(['Premium','Express']).astype(int)
df['is_residential'] = (df['recipient_type']=='Residential').astype(int)

# Driver experience
df = df.merge(drivers[['driver_id','joined_on']], on='driver_id', how='left')
df['driver_tenure_days'] = (df['actual_departure_at']-df['joined_on']).dt.days

# Vehicle info
df = df.merge(vehicles[['vehicle_id','vehicle_type','commissioned_on']], 
              on='vehicle_id', how='left')
df['vehicle_age_days'] = (df['actual_departure_at']-
                           df['commissioned_on']).dt.days

# Parcel characteristics
parcel_agg = parcels.groupby('consignment_id').agg({
    'parcel_id':'count','weight_kg':'sum','fragile_flag':'max'
}).rename(columns={'parcel_id':'num_parcels','weight_kg':'total_weight_kg',
                   'fragile_flag':'has_fragile'})
df = df.merge(parcel_agg, on='consignment_id', how='left')

# Weather
forecast = forecast.sort_values('forecast_issued_at')
df = df.merge(forecast.drop_duplicates('route_id',keep='last')[
    ['route_id','forecast_rain_mm','forecast_traffic_index']], 
    on='route_id', how='left')

feature_cols = ['departure_delay_min','planned_stops','planned_distance_km',
    'stop_position_pct','buffer_time_min','geo_quality_score',
    'typical_access_score','is_premium','is_residential',
    'driver_tenure_days','vehicle_age_days','num_parcels',
    'total_weight_kg','has_fragile','forecast_rain_mm',
    'forecast_traffic_index','is_late_stop','stops_per_km']

print(f"✅ Created {len(feature_cols)} features")

# Save for Part 2
df_model = df[df['promise_missed'].notna()].copy()
df_model.to_pickle('part1_output.pkl')
print(f"\n✅ Saved part1_output.pkl")
print("   Run solution_part2.py next!")
