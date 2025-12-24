"""
API Routes for Healthcare Risk Assessment.

Endpoints:
- GET /api/health - Health check
- GET /api/patients - Fetch all patients with risk scores
- GET /api/assessment - Run full assessment and get alert lists
- POST /api/submit - Submit assessment to the API
- POST /api/run-and-submit - Run assessment and submit in one call
"""
from flask import jsonify, request
from app.api import api_bp
from app.services.assessment_service import AssessmentService


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'Healthcare Risk Assessment API'
    })


@api_bp.route('/patients', methods=['GET'])
def get_patients():
    """
    Fetch all patients and calculate their risk scores.
    
    Returns:
        JSON with all patients and their risk assessments
    """
    try:
        service = AssessmentService()
        risk_results = service.fetch_and_analyze_patients()
        
        return jsonify({
            'success': True,
            'count': len(risk_results),
            'patients': risk_results
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/assessment', methods=['GET'])
def run_assessment():
    """
    Run the full risk assessment and generate alert lists.
    
    Returns:
        JSON with risk results, alert lists, and summary
    """
    try:
        service = AssessmentService()
        result = service.run_assessment()
        
        return jsonify({
            'success': True,
            **result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/submit', methods=['POST'])
def submit_assessment():
    """
    Submit assessment results to the DemoMed API.
    
    Request body (optional - if not provided, runs fresh assessment):
        {
            "high_risk_patients": ["DEMO001", ...],
            "fever_patients": ["DEMO002", ...],
            "data_quality_issues": ["DEMO003", ...]
        }
    
    Returns:
        API response with score and feedback
    """
    try:
        service = AssessmentService()
        
        # Check if custom lists were provided
        data = request.get_json() or {}
        
        if all(key in data for key in ['high_risk_patients', 'fever_patients', 'data_quality_issues']):
            # Use provided lists
            alert_lists = data
        else:
            # Run fresh assessment
            assessment = service.run_assessment()
            alert_lists = assessment['alert_lists']
        
        # Submit to API
        response = service.submit_assessment(alert_lists)
        
        return jsonify({
            'success': True,
            'submitted_lists': alert_lists,
            'api_response': response
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/run-and-submit', methods=['POST'])
def run_and_submit():
    """
    Run the complete assessment workflow and submit results.
    
    This is the main endpoint to use for the assessment.
    It fetches all patients, calculates risks, and submits in one call.
    
    Returns:
        Complete assessment data and submission response
    """
    try:
        service = AssessmentService()
        result = service.run_and_submit()
        
        return jsonify({
            'success': True,
            **result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
