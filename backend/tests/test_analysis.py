"""
Unit tests for email analysis engine

Tests all detection functions and integration points.
Run with: pytest tests/test_analysis.py -v
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from analysis_engine import (
    check_url_shorteners,
    check_suspicious_tlds,
    check_lookalike_domains,
    check_urgency_language,
    check_generic_greeting,
    check_phishing_keywords,
    check_sender_mismatch,
    extract_urls,
    analyze_email
)


def test_url_shortener_detection():
    """Test URL shortener detection"""
    urls = ['http://bit.ly/abc123', 'https://example.com']
    detected, shorteners = check_url_shorteners(urls)
    assert detected == True
    assert 'bit.ly' in shorteners


def test_suspicious_tld_detection():
    """Test suspicious TLD detection"""
    urls = ['http://phishing-site.tk', 'https://legitimate.com']
    detected, tlds = check_suspicious_tlds(urls)
    assert detected == True
    assert '.tk' in tlds


def test_lookalike_domain_detection():
    """Test typosquatting detection"""
    urls = ['http://paypa1.com/login']  # Note the '1' instead of 'l'
    detected, domains = check_lookalike_domains(urls)
    assert detected == True


def test_urgency_language_detection():
    """Test urgency keyword detection"""
    text = "You must act immediately to avoid suspension!"
    detected, keywords = check_urgency_language(text)
    assert detected == True
    assert 'immediately' in keywords


def test_generic_greeting_detection():
    """Test generic greeting detection"""
    text_generic = "Dear Customer, please verify your account."
    text_personalized = "Hi John, hope you're doing well."
    
    assert check_generic_greeting(text_generic) == True
    assert check_generic_greeting(text_personalized) == False


def test_phishing_keywords_detection():
    """Test phishing keyword detection"""
    text = "Please verify your account and confirm your password."
    detected, keywords = check_phishing_keywords(text)
    assert detected == True
    assert len(keywords) > 0


def test_url_extraction():
    """Test URL extraction from text"""
    text = "Click here: http://example.com and also https://test.org"
    urls = extract_urls(text)
    assert len(urls) == 2
    assert 'http://example.com' in urls
    assert 'https://test.org' in urls


def test_benign_email_analysis():
    """Test analysis of benign email"""
    email_data = {
        'headers': 'From: notifications@linkedin.com\nSubject: Weekly update',
        'body': 'Hi John, here is your weekly profile summary from LinkedIn.'
    }
    
    result = analyze_email(email_data)
    
    assert result['risk_score'] <= 30
    assert result['classification'] == 'benign'


def test_phishing_email_analysis():
    """Test analysis of obvious phishing email"""
    email_data = {
        'headers': 'From: security@paypa1-verify.tk\nSubject: URGENT ACTION REQUIRED',
        'body': '''Dear Customer,
        
        Your account will be suspended immediately if you don't verify.
        Click here now: http://bit.ly/verify-urgent
        
        Act now!'''
    }
    
    result = analyze_email(email_data)
    
    assert result['risk_score'] >= 60
    assert result['classification'] == 'likely_phishing'
    assert len(result['indicators']) > 3


def test_suspicious_email_analysis():
    """Test analysis of suspicious email"""
    email_data = {
        'headers': 'From: billing@amaz0n-services.xyz\nSubject: Invoice',
        'body': 'Hello, please update your payment information.'
    }
    
    result = analyze_email(email_data)
    
    assert 30 < result['risk_score'] < 70
    assert result['classification'] in ['suspicious', 'likely_phishing']


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
