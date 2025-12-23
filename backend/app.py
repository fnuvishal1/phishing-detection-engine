"""
Flask Backend for Phishing Email Triage System

This API endpoint receives email data and performs security analysis
combining rule-based detection with LLM-powered classification.

Author: Cybersecurity Portfolio Project
Purpose: Demonstrate SOC automation and threat detection skills
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import time
from analysis_engine import analyze_email
import logging

# Initialize Flask app
app = Flask(__name__)

# CORS Configuration
# Production: Replace '*' with specific frontend domain
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Logging configuration for audit trail
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for monitoring and load balancers
    
    Returns:
        JSON: Service status and version
    """
    return jsonify({
        "status": "healthy",
        "service": "phishing-triage-api",
        "version": "1.0.0"
    }), 200


@app.route('/api/analyze', methods=['POST'])
def analyze_email_endpoint():
    """
    Main analysis endpoint for phishing detection
    
    Accepts email data and returns comprehensive security analysis
    including risk score, classification, indicators, and recommendations.
    
    Request Body (JSON):
        {
            "headers": "From: sender@domain.com\\nSubject: ...",
            "body": "Email content text...",
            "metadata": {  // Optional
                "reported_by": "user@company.com",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }
    
    Returns:
        JSON: Analysis results with risk assessment
        
    Error Responses:
        400: Invalid request format
        500: Server error during analysis
    """
    start_time = time.time()
    
    try:
        # Input validation
        if not request.is_json:
            logger.warning("Non-JSON request received")
            return jsonify({
                "error": "Content-Type must be application/json"
            }), 400
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('body'):
            logger.warning("Missing email body in request")
            return jsonify({
                "error": "Email body is required"
            }), 400
        
        # Extract email components
        email_data = {
            'headers': data.get('headers', ''),
            'body': data.get('body', ''),
            'metadata': data.get('metadata', {})
        }
        
        # Log analysis request (exclude sensitive content in production)
        logger.info(f"Analysis requested - Headers length: {len(email_data['headers'])}, "
                   f"Body length: {len(email_data['body'])}")
        
        # Perform security analysis
        analysis_result = analyze_email(email_data)
        
        # Add timing metadata
        analysis_time_ms = int((time.time() - start_time) * 1000)
        analysis_result['analysis_time_ms'] = analysis_time_ms
        
        # Log result for metrics
        logger.info(f"Analysis complete - Risk: {analysis_result['risk_score']}, "
                   f"Classification: {analysis_result['classification']}, "
                   f"Time: {analysis_time_ms}ms")
        
        return jsonify(analysis_result), 200
    
    except ValueError as ve:
        # Handle validation errors
        logger.error(f"Validation error: {str(ve)}")
        return jsonify({
            "error": "Invalid input data",
            "details": str(ve)
        }), 400
    
    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Analysis error: {str(e)}", exc_info=True)
        return jsonify({
            "error": "Internal server error during analysis",
            "details": "Please contact system administrator"
        }), 500


@app.route('/api/indicators', methods=['GET'])
def get_indicators():
    """
    Returns list of all detection indicators used by the system
    
    Useful for documentation and analyst training.
    
    Returns:
        JSON: Categorized list of detection rules
    """
    from analysis_engine import (
        URL_SHORTENERS, SUSPICIOUS_TLDS, PHISHING_KEYWORDS,
        URGENCY_KEYWORDS, GENERIC_GREETINGS
    )
    
    return jsonify({
        "url_shorteners": list(URL_SHORTENERS),
        "suspicious_tlds": list(SUSPICIOUS_TLDS),
        "phishing_keywords": list(PHISHING_KEYWORDS),
        "urgency_keywords": list(URGENCY_KEYWORDS),
        "generic_greetings": list(GENERIC_GREETINGS)
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "error": "Endpoint not found",
        "available_endpoints": ["/api/health", "/api/analyze", "/api/indicators"]
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        "error": "Internal server error"
    }), 500


if __name__ == '__main__':
    # Development server configuration
    # Production: Use gunicorn or uwsgi
    print("=" * 60)
    print("🛡️  Phishing Email Triage API Server")
    print("=" * 60)
    print("📍 Server: http://localhost:5000")
    print("🔍 Health Check: http://localhost:5000/api/health")
    print("🎯 Analysis Endpoint: POST http://localhost:5000/api/analyze")
    print("=" * 60)
    
    # Run with debug mode (disable in production)
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,  # Set to False in production
        threaded=True  # Handle multiple requests
    )
