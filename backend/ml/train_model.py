import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os
import json
import argparse

MODEL_FEATURES = ['tenure', 'monthly_charges', 'total_charges', 'contract']
COLUMN_ALIASES = {
    'tenure': ['tenure', 'tenure_months', 'months_active', 'months_with_company'],
    'monthly_charges': ['monthly_charges', 'monthlycharges', 'monthly_charge', 'monthly_fee', 'monthly_revenue'],
    'total_charges': ['total_charges', 'totalcharges', 'total_charge', 'lifetime_value', 'total_revenue'],
    'contract': ['contract', 'contract_type', 'plan', 'subscription_plan'],
    'churn': ['churn', 'churned', 'is_churned', 'churn_flag', 'attrition'],
}

def load_training_data(path):
    df = pd.read_csv(path)
    df.columns = [str(column).strip().lower().replace('-', '_').replace(' ', '_') for column in df.columns]
    aliases = {alias: target for target, names in COLUMN_ALIASES.items() for alias in names}
    df = df.rename(columns={column: aliases.get(column, column) for column in df.columns})
    required = MODEL_FEATURES + ['churn']
    missing = sorted(set(required) - set(df.columns))
    if missing:
        raise ValueError(f'Missing required training columns after normalization: {", ".join(missing)}')
    for column in ['tenure', 'monthly_charges', 'total_charges', 'churn']:
        df[column] = pd.to_numeric(df[column], errors='coerce')
    df = df.dropna(subset=required)
    if df.empty:
        raise ValueError('The training dataset has no valid rows.')
    return df

def train(data_path=None):
    if data_path:
        print(f'Loading training data from {data_path}...')
        df = load_training_data(data_path)
        X = df[MODEL_FEATURES]
        y = df['churn'].astype(int)
    else:
        print('Generating synthetic data...')
        # Generate synthetic Telco dataset for demo.
        np.random.seed(42)
        n = 1000
        tenure = np.random.randint(1, 72, size=n)
        monthly_charges = np.random.uniform(20, 120, size=n)
        total_charges = tenure * monthly_charges
        contract = np.random.choice(['Month-to-month', 'One year', 'Two year'], size=n)
        prob = np.zeros(n)
        prob[contract == 'Month-to-month'] += 0.4
        prob[tenure < 12] += 0.3
        prob += np.random.uniform(-0.1, 0.1, size=n)
        churn = (prob > 0.5).astype(int)
        df = pd.DataFrame({
            'tenure': tenure,
            'monthly_charges': monthly_charges,
            'total_charges': total_charges,
            'contract': contract,
            'churn': churn
        })
        X = df[MODEL_FEATURES]
        y = df['churn']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), ['tenure', 'monthly_charges', 'total_charges']),
            ('cat', OneHotEncoder(), ['contract'])
        ])
    
    rf = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=5)
    
    pipeline = Pipeline(steps=[('preprocessor', preprocessor),
                               ('classifier', rf)])
                               
    print("Training Random Forest model...")
    pipeline.fit(X_train, y_train)
    
    y_pred = pipeline.predict(X_test)
    
    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred),
        'recall': recall_score(y_test, y_pred),
        'f1': f1_score(y_test, y_pred)
    }
    
    print(f"Metrics: {metrics}")
    
    os.makedirs(os.path.dirname(__file__), exist_ok=True)
    output_path = os.path.join(os.path.dirname(__file__), 'churn_model.joblib')
    joblib.dump(pipeline, output_path)
    
    with open(os.path.join(os.path.dirname(__file__), 'metrics.json'), "w") as f:
        json.dump(metrics, f)
        
    print(f"Model saved to {output_path}")
    
    # Save demo csv
    if not data_path:
        os.makedirs("data", exist_ok=True)
        df.to_csv("data/demo_customers.csv", index=False)
        print("Demo dataset saved to data/demo_customers.csv")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train the RetainIQ churn model.')
    parser.add_argument('--data', help='CSV with model fields and a churn label. Common column aliases are supported.')
    args = parser.parse_args()
    train(args.data)
