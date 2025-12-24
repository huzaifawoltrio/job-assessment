#!/usr/bin/env python3
"""Debug script to analyze patient risk scores."""
import os
import sys

backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

from dotenv import load_dotenv
load_dotenv(os.path.join(backend_dir, '.env'))

from flask import Flask
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

with app.app_context():
    from app.services.api_client import HealthcareAPIClient
    from app.services.risk_calculator import RiskCalculator
    
    client = HealthcareAPIClient()
    calc = RiskCalculator()
    
    patients = client.get_all_patients()
    
    print("\n" + "=" * 100)
    print("ALL PATIENTS WITH RISK BREAKDOWN")
    print("=" * 100)
    
    high_risk = []
    
    for p in patients:
        result = calc.calculate_total_risk(p)
        
        bp_score, bp_valid = calc.calculate_bp_score(p.get('blood_pressure'))
        temp_score, temp_valid = calc.calculate_temp_score(p.get('temperature'))
        age_score, age_valid = calc.calculate_age_score(p.get('age'))
        
        marker = ">>> HIGH RISK" if result['total_score'] >= 4 else ""
        dq = "DQ_ISSUE" if result['has_data_quality_issue'] else ""
        
        print(f"{p.get('patient_id'):10} | BP: {str(p.get('blood_pressure')):15} -> {bp_score} | "
              f"Temp: {str(p.get('temperature')):10} -> {temp_score} | "
              f"Age: {str(p.get('age')):5} -> {age_score} | "
              f"TOTAL: {result['total_score']} {marker} {dq}")
        
        if result['total_score'] >= 4:
            high_risk.append(p.get('patient_id'))
    
    print("\n" + "=" * 100)
    print(f"HIGH RISK PATIENTS ({len(high_risk)}): {high_risk}")
