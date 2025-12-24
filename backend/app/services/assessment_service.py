"""
Assessment Service - Main orchestrator for the Healthcare Risk Assessment.

This service:
1. Fetches all patients from the API
2. Calculates risk scores for each patient
3. Categorizes patients into alert lists
4. Submits results to the assessment API
"""
from app.services.api_client import HealthcareAPIClient
from app.services.risk_calculator import RiskCalculator


class AssessmentService:
    """
    Orchestrates the complete healthcare risk assessment workflow.
    
    Workflow:
    1. Fetch all patients (handles pagination automatically)
    2. Calculate risk scores for each patient
    3. Generate alert lists:
       - High-risk patients (score >= 4)
       - Fever patients (temp >= 99.6°F)
       - Data quality issues (invalid/missing data)
    4. Submit results and get feedback
    """
    
    def __init__(self):
        self.api_client = HealthcareAPIClient()
        self.calculator = RiskCalculator()
    
    def fetch_and_analyze_patients(self):
        """
        Fetch all patients and calculate their risk scores.
        
        Returns:
            list of patient risk assessment results
        """
        # Step 1: Fetch all patients from API
        patients = self.api_client.get_all_patients()
        
        # Step 2: Calculate risk for each patient
        results = []
        for patient in patients:
            risk_result = self.calculator.calculate_total_risk(patient)
            results.append(risk_result)
        
        return results
    
    def generate_alert_lists(self, risk_results):
        """
        Generate the three required alert lists from risk results.
        
        Args:
            risk_results: List of patient risk assessment results
        
        Returns:
            dict with three lists:
            - high_risk_patients: IDs with total score >= 4
            - fever_patients: IDs with temperature >= 99.6°F
            - data_quality_issues: IDs with invalid/missing data
        """
        high_risk_patients = []
        fever_patients = []
        data_quality_issues = []
        
        for result in risk_results:
            patient_id = result['patient_id']
            
            # High-risk: total score >= 4
            if result['total_score'] >= 4:
                high_risk_patients.append(patient_id)
            
            # Fever: temperature >= 99.6°F
            if result['has_fever']:
                fever_patients.append(patient_id)
            
            # Data quality: any invalid/missing data
            if result['has_data_quality_issue']:
                data_quality_issues.append(patient_id)
        
        return {
            'high_risk_patients': high_risk_patients,
            'fever_patients': fever_patients,
            'data_quality_issues': data_quality_issues
        }
    
    def run_assessment(self):
        """
        Run the complete assessment workflow.
        
        Returns:
            dict with:
            - risk_results: Detailed risk data for all patients
            - alert_lists: The three categorized lists
            - summary: Quick stats about the assessment
        """
        print("=" * 60)
        print("HEALTHCARE RISK ASSESSMENT")
        print("=" * 60)
        
        # Fetch and analyze all patients
        print("\n[1/3] Fetching patients from API...")
        risk_results = self.fetch_and_analyze_patients()
        
        # Generate alert lists
        print("\n[2/3] Analyzing risk scores...")
        alert_lists = self.generate_alert_lists(risk_results)
        
        # Print summary
        print("\n[3/3] Assessment Complete!")
        print("-" * 40)
        print(f"Total patients analyzed: {len(risk_results)}")
        print(f"High-risk patients (score >= 4): {len(alert_lists['high_risk_patients'])}")
        print(f"Fever patients (temp >= 99.6°F): {len(alert_lists['fever_patients'])}")
        print(f"Data quality issues: {len(alert_lists['data_quality_issues'])}")
        print("-" * 40)
        
        return {
            'risk_results': risk_results,
            'alert_lists': alert_lists,
            'summary': {
                'total_patients': len(risk_results),
                'high_risk_count': len(alert_lists['high_risk_patients']),
                'fever_count': len(alert_lists['fever_patients']),
                'data_quality_count': len(alert_lists['data_quality_issues'])
            }
        }
    
    def submit_assessment(self, alert_lists):
        """
        Submit the assessment results to the API.
        
        Args:
            alert_lists: dict with high_risk_patients, fever_patients, data_quality_issues
        
        Returns:
            API response with score and feedback
        """
        print("\n" + "=" * 60)
        print("SUBMITTING ASSESSMENT")
        print("=" * 60)
        
        response = self.api_client.submit_assessment(
            high_risk_patients=alert_lists['high_risk_patients'],
            fever_patients=alert_lists['fever_patients'],
            data_quality_issues=alert_lists['data_quality_issues']
        )
        
        # Print results
        if response.get('success'):
            results = response.get('results', {})
            print(f"\n✅ Score: {results.get('score', 'N/A')} / 100")
            print(f"   Status: {results.get('status', 'N/A')}")
            print(f"   Attempts remaining: {results.get('remaining_attempts', 'N/A')}")
            
            # Print feedback
            feedback = results.get('feedback', {})
            if feedback.get('strengths'):
                print("\nStrengths:")
                for s in feedback['strengths']:
                    print(f"   {s}")
            if feedback.get('issues'):
                print("\nAreas to improve:")
                for i in feedback['issues']:
                    print(f"   {i}")
        else:
            print(f"\n❌ Submission failed: {response.get('message', 'Unknown error')}")
        
        return response
    
    def run_and_submit(self):
        """
        Convenience method to run the full assessment and submit results.
        
        Returns:
            dict with assessment data and submission response
        """
        # Run assessment
        assessment = self.run_assessment()
        
        # Submit results
        submission = self.submit_assessment(assessment['alert_lists'])
        
        return {
            'assessment': assessment,
            'submission': submission
        }
