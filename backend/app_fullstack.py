"""
Updated Flask app to serve React frontend + API endpoints
Serves the complete full-stack application from one URL
"""

from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import time
import os
from analysis_engine import analyze_email
import logging

# Initialize Flask app
app = Flask(__name__, static_folder='static', static_url_path='')

# CORS Configuration - Allow all origins for public demo
CORS(app, resources={r"/*": {"origins": "*"}})

# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Serve React App
@app.route('/')
def serve_react_app():
    """Serve the main React application"""
    try:
        return send_from_directory(app.static_folder, 'index.html')
    except FileNotFoundError:
        return jsonify({"error": "Frontend not found. Please build the React app first."}), 404

@app.route('/<path:path>')
def serve_react_assets(path):
    """Serve React static assets"""
    try:
        return send_from_directory(app.static_folder, path)
    except FileNotFoundError:
        # If asset not found, serve index.html (for React Router)
        return send_from_directory(app.static_folder, 'index.html')

# API Routes
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "phishing-triage-fullstack",
        "version": "1.0.0",
        "frontend": "React served",
        "backend": "Flask API active"
    }), 200

@app.route('/api/analyze', methods=['POST'])
def analyze_email_endpoint():
    """Main analysis endpoint"""
    start_time = time.time()
    
    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400
        
        data = request.get_json()
        
        if not data.get('body'):
            return jsonify({"error": "Email body is required"}), 400
        
        email_data = {
            'headers': data.get('headers', ''),
            'body': data.get('body', ''),
            'metadata': data.get('metadata', {})
        }
        
        logger.info(f"Analysis requested - Body length: {len(email_data['body'])}")
        
        # Perform security analysis
        analysis_result = analyze_email(email_data)
        
        # Add timing metadata
        analysis_time_ms = int((time.time() - start_time) * 1000)
        analysis_result['analysis_time_ms'] = analysis_time_ms
        
        logger.info(f"Analysis complete - Risk: {analysis_result['risk_score']}")
        
        return jsonify(analysis_result), 200
    
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "details": "Analysis failed"
        }), 500

@app.route('/api/indicators', methods=['GET'])
def get_indicators():
    """Get detection indicators"""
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

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)