"""
Unit tests for Flask API endpoints

Tests API routing, validation, and error handling.
Run with: pytest tests/test_api.py -v
"""

import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from app import app as flask_app


@pytest.fixture
def app():
    """Create test Flask app"""
    flask_app.config['TESTING'] = True
    return flask_app


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get('/api/health')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'
    assert 'version' in data


def test_analyze_endpoint_success(client):
    """Test successful email analysis"""
    payload = {
        'headers': 'From: test@example.com\nSubject: Test',
        'body': 'This is a test email body.'
    }
    
    response = client.post(
        '/api/analyze',
        data=json.dumps(payload),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    
    # Verify response structure
    assert 'risk_score' in data
    assert 'classification' in data
    assert 'indicators' in data
    assert 'explanation' in data
    assert 'recommended_action' in data
    
    # Verify data types
    assert isinstance(data['risk_score'], int)
    assert 0 <= data['risk_score'] <= 100
    assert isinstance(data['indicators'], list)


def test_analyze_endpoint_missing_body(client):
    """Test analysis with missing email body"""
    payload = {
        'headers': 'From: test@example.com'
        # Missing 'body' field
    }
    
    response = client.post(
        '/api/analyze',
        data=json.dumps(payload),
        content_type='application/json'
    )
    
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data


def test_analyze_endpoint_invalid_json(client):
    """Test analysis with invalid JSON"""
    response = client.post(
        '/api/analyze',
        data='invalid json',
        content_type='application/json'
    )
    
    assert response.status_code in [400, 500]


def test_analyze_endpoint_non_json(client):
    """Test analysis with non-JSON content type"""
    response = client.post(
        '/api/analyze',
        data='body=test',
        content_type='application/x-www-form-urlencoded'
    )
    
    assert response.status_code == 400


def test_indicators_endpoint(client):
    """Test indicators listing endpoint"""
    response = client.get('/api/indicators')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    
    # Verify expected keys
    assert 'url_shorteners' in data
    assert 'suspicious_tlds' in data
    assert 'phishing_keywords' in data
    
    # Verify data types
    assert isinstance(data['url_shorteners'], list)
    assert isinstance(data['suspicious_tlds'], list)


def test_404_error(client):
    """Test 404 error handling"""
    response = client.get('/api/nonexistent')
    
    assert response.status_code == 404
    data = json.loads(response.data)
    assert 'error' in data


def test_phishing_email_detection(client):
    """Test detection of obvious phishing"""
    payload = {
        'headers': 'From: phishing@malicious.tk\nSubject: URGENT',
        'body': 'Click here immediately: http://bit.ly/phish to verify your account!'
    }
    
    response = client.post(
        '/api/analyze',
        data=json.dumps(payload),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    
    assert data['risk_score'] > 50
    assert data['classification'] in ['suspicious', 'likely_phishing']
    assert len(data['indicators']) > 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
