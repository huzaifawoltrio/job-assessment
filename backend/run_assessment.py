#!/usr/bin/env python3
"""
Standalone script to run the Healthcare Risk Assessment.

This script can be run directly without starting the Flask server.
Useful for quick testing and one-off assessment runs.

Usage:
    python run_assessment.py
"""
import os
import sys

# Add the backend directory to the path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

# Load .env from the backend directory
from dotenv import load_dotenv
load_dotenv(os.path.join(backend_dir, '.env'))

from flask import Flask
from config import Config


def main():
    """Run the assessment and submit results."""
    
    # Create a minimal Flask app for config context
    app = Flask(__name__)
    app.config.from_object(Config)
    
    with app.app_context():
        from app.services.assessment_service import AssessmentService
        
        # Run the full assessment
        service = AssessmentService()
        result = service.run_and_submit()
        
        # Print detailed results
        print("\n" + "=" * 60)
        print("DETAILED RESULTS")
        print("=" * 60)
        
        alert_lists = result['assessment']['alert_lists']
        
        print(f"\nHigh-Risk Patients ({len(alert_lists['high_risk_patients'])}):")
        print(f"  {alert_lists['high_risk_patients']}")
        
        print(f"\nFever Patients ({len(alert_lists['fever_patients'])}):")
        print(f"  {alert_lists['fever_patients']}")
        
        print(f"\nData Quality Issues ({len(alert_lists['data_quality_issues'])}):")
        print(f"  {alert_lists['data_quality_issues']}")
        
        return result


if __name__ == '__main__':
    main()
