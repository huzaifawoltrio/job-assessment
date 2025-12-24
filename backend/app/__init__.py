"""
Flask Application Factory for Healthcare Risk Assessment.

This module creates and configures the Flask application using
the application factory pattern for better testing and scalability.
"""
from flask import Flask
from flask_cors import CORS
from config import Config


def create_app(config_class=Config):
    """
    Create and configure the Flask application.
    
    Args:
        config_class: Configuration class to use (default: Config)
    
    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Enable CORS for frontend integration
    CORS(app)
    
    # Register API blueprint
    from app.api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Root health check
    @app.route('/')
    def index():
        return {
            'service': 'Healthcare Risk Assessment API',
            'version': '1.0.0',
            'endpoints': {
                'health': '/api/health',
                'patients': '/api/patients',
                'assessment': '/api/assessment',
                'submit': '/api/submit',
                'run_and_submit': '/api/run-and-submit'
            }
        }
    
    return app
