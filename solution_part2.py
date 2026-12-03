#!/usr/bin/env python3
"""
RouteSure Complete Solution - Part 2: Modeling & Evaluation
Steps 10-11: Train/Test Split, Model Training, Business Impact
"""
import warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_auc_score, confusion_matrix, classification_report

np.random.seed(42)

print("="*80)
print("ROUTESURE SOLUTION PART 2: MODELING & EVALUATION")
print("="*80)

# Load data from Part 1
print("\nLoading data from Part 1...")
df_model = pd.read_pickle('part1_output.pkl')

feature_cols = ['departure_delay_min','planned_stops','planned_distance_km',
    'stop_position_pct','buffer_time_min','geo_quality_score',
    'typical_access_score','is_premium','is_residential',
    'driver_tenure_days','vehicle_age_days','num_parcels',
    'total_weight_kg','has_fragile','forecast_rain_mm',
    'forecast_traffic_index','is_late_stop','stops_per_km']

print(f"✅ Loaded {len(df_model):,} rows")

# STEP 10: Chronological split
print("\n" + "="*80)
print("STEP 10: CHRONOLOGICAL TRAIN/TEST SPLIT")
print("="*80)

split_date = df_model['actual_departure_at'].quantile(0.8)
train = df_model[df_model['actual_departure_at'] < split_date]
test = df_model[df_model['actual_departure_at'] >= split_date]

print(f"\nSplit at: {split_date}")
print(f"Train: {len(train):,} rows ({100*train['promise_missed'].mean():.2f}% miss)")
print(f"Test:  {len(test):,} rows ({100*test['promise_missed'].mean():.2f}% miss)")

X_train, y_train = train[feature_cols], train['promise_missed']
X_test, y_test = test[feature_cols], test['promise_missed']

# STEP 11: Model training
print("\n" + "="*80)
print("STEP 11: MODEL TRAINING & EVALUATION")
print("="*80)

# Impute and scale
imputer = SimpleImputer(strategy='median')
scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(imputer.fit_transform(X_train))
X_test_scaled = scaler.transform(imputer.transform(X_test))

# Train
print("\nTraining Logistic Regression...")
model = LogisticRegression(random_state=42, max_iter=1000, class_weight='balanced')
model.fit(X_train_scaled, y_train)

# Predict
y_test_proba = model.predict_proba(X_test_scaled)[:, 1]
y_test_pred = model.predict(X_test_scaled)

# Evaluate
print(f"\n✅ Test ROC-AUC: {roc_auc_score(y_test, y_test_proba):.4f}")
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_test_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_test_pred, 
      target_names=['Promise Met','Promise Missed']))

# Feature importance
feat_imp = pd.DataFrame({
    'feature': feature_cols,
    'coefficient': model.coef_[0]
}).sort_values('coefficient', key=abs, ascending=False)
print("\nTop 10 Important Features:")
print(feat_imp.head(10).to_string(index=False))

# Business impact
print("\n" + "="*80)
print("BUSINESS IMPACT SIMULATION")
print("="*80)

test_scored = test.copy()
test_scored['risk_score'] = y_test_proba
top_15_daily = test_scored.sort_values('risk_score', ascending=False).groupby(
    test_scored['actual_departure_at'].dt.date).head(15)

captured = top_15_daily['promise_missed'].sum()
total_at_risk = test['promise_missed'].sum()

print(f"\nWith 15 interventions per day:")
print(f"  Flagged: {len(top_15_daily):,} consignments")
print(f"  At-risk caught: {captured}")
print(f"  Precision: {100*top_15_daily['promise_missed'].mean():.2f}%")
print(f"  Recall: {100*captured/total_at_risk:.2f}%")

intervention_cost = len(top_15_daily) * 120
prevented_cost = captured * 350
net_benefit = prevented_cost - intervention_cost

print(f"\nFinancial Impact:")
print(f"  Intervention cost: ₹{intervention_cost:,}")
print(f"  Prevented losses: ₹{prevented_cost:,}")
print(f"  Net benefit: ₹{net_benefit:,}")
print(f"  ROI: {100*net_benefit/intervention_cost:.1f}%")

# Save outputs
print("\n" + "="*80)
print("SAVING OUTPUTS")
print("="*80)

output_cols = ['consignment_id','route_id','actual_departure_at',
               'promise_missed'] + feature_cols
df_model[output_cols].to_csv('final_model_data.csv', index=False)
print("✅ Saved: final_model_data.csv")

feat_imp.to_csv('feature_dictionary.csv', index=False)
print("✅ Saved: feature_dictionary.csv")

print("\n" + "="*80)
print("SOLUTION COMPLETE ✅")
print("="*80)
print("""
Key Takeaways:
1. Consignment-level prediction unit matches operational decision
2. 18 features from 6+ tables, all available at dispatch
3. Chronological split prevents data leakage
4. Model achieves positive ROI by prioritizing top 15 at-risk deliveries
5. Deploy to score new dispatches daily and intervene proactively

Files created:
- final_model_data.csv (modeling dataset)
- feature_dictionary.csv (feature documentation)
""")
