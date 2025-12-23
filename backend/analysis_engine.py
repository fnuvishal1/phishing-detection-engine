"""
Email Analysis Engine - Rule-Based + LLM Detection

This module contains the core security analysis logic for detecting
phishing emails using both traditional rule-based methods and AI-powered
contextual analysis.

Detection Methods:
1. URL analysis (shorteners, suspicious domains)
2. TLD reputation checking
3. Sender verification
4. Content analysis (urgency, personalization)
5. LLM-powered contextual understanding

Author: Cybersecurity Portfolio Project
"""

import re
from typing import Dict, List, Tuple
from urllib.parse import urlparse

# ============================================================================
# THREAT INTELLIGENCE - Detection Patterns
# ============================================================================

# URL shorteners commonly used in phishing campaigns
URL_SHORTENERS = {
    'bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'ow.ly',
    'is.gd', 'buff.ly', 'adf.ly', 'shorte.st', 'clk.im'
}

# Suspicious top-level domains (TLDs) with high phishing correlation
# Source: Spamhaus, APWG statistics
SUSPICIOUS_TLDS = {
    '.tk', '.ml', '.ga', '.cf', '.gq',  # Free domains (high abuse)
    '.xyz', '.top', '.work', '.click',   # New gTLDs (popular with attackers)
    '.link', '.download', '.stream'
}

# Phishing-related keywords in email content
PHISHING_KEYWORDS = {
    'verify account', 'confirm identity', 'suspended account',
    'unusual activity', 'update payment', 'confirm password',
    'validate information', 'secure your account', 'billing problem',
    'click here now', 'limited time', 'expire', 'locked account'
}

# Urgency indicators (social engineering tactic)
URGENCY_KEYWORDS = {
    'immediately', 'urgent', 'asap', 'right now', 'within 24 hours',
    'act now', 'expire today', 'final notice', 'last chance',
    'respond now', 'time sensitive'
}

# Generic greetings (lack of personalization = red flag)
GENERIC_GREETINGS = {
    'dear customer', 'dear user', 'dear member', 'hello user',
    'dear sir/madam', 'valued customer', 'dear account holder'
}

# Common lookalike character substitutions (homograph attacks)
LOOKALIKE_PATTERNS = {
    '0': 'o', '1': 'l', '1': 'i', '3': 'e', '4': 'a',
    '5': 's', '7': 't', '8': 'b', '9': 'g'
}

# Legitimate domains for lookalike detection
LEGITIMATE_DOMAINS = {
    'paypal.com', 'amazon.com', 'microsoft.com', 'google.com',
    'apple.com', 'facebook.com', 'netflix.com', 'linkedin.com',
    'instagram.com', 'twitter.com', 'chase.com', 'wellsfargo.com'
}


# ============================================================================
# ANALYSIS FUNCTIONS
# ============================================================================

def extract_urls(text: str) -> List[str]:
    """
    Extract all URLs from email text using regex pattern matching
    
    Args:
        text: Email body or headers
        
    Returns:
        List of extracted URLs
    """
    # Comprehensive URL regex pattern
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.findall(url_pattern, text, re.IGNORECASE)


def extract_sender_domain(headers: str) -> str:
    """
    Extract domain from From: header
    
    Args:
        headers: Email headers string
        
    Returns:
        Sender domain or empty string
    """
    from_match = re.search(r'From:.*?@([\w\.-]+)', headers, re.IGNORECASE)
    return from_match.group(1).lower() if from_match else ''


def check_url_shorteners(urls: List[str]) -> Tuple[bool, List[str]]:
    """
    Detect URL shortening services in email links
    
    Why this matters: Attackers use shorteners to hide malicious destinations
    and bypass URL reputation filters.
    
    Args:
        urls: List of URLs extracted from email
        
    Returns:
        Tuple of (is_detected, list_of_detected_shorteners)
    """
    detected = []
    for url in urls:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        for shortener in URL_SHORTENERS:
            if shortener in domain:
                detected.append(shortener)
    
    return len(detected) > 0, detected


def check_suspicious_tlds(urls: List[str]) -> Tuple[bool, List[str]]:
    """
    Check for high-risk top-level domains
    
    Why this matters: Free/cheap TLDs are disproportionately used in
    phishing campaigns due to low cost and minimal registration requirements.
    
    Args:
        urls: List of URLs
        
    Returns:
        Tuple of (is_detected, list_of_suspicious_tlds)
    """
    detected = []
    for url in urls:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        for tld in SUSPICIOUS_TLDS:
            if domain.endswith(tld):
                detected.append(tld)
    
    return len(detected) > 0, detected


def check_lookalike_domains(urls: List[str]) -> Tuple[bool, List[str]]:
    """
    Detect typosquatting and homograph attacks
    
    Why this matters: Attackers register domains that look similar to
    legitimate brands (e.g., paypa1.com instead of paypal.com)
    
    Args:
        urls: List of URLs
        
    Returns:
        Tuple of (is_detected, list_of_lookalike_domains)
    """
    detected = []
    
    for url in urls:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # Check for numeric character substitutions
        for legit_domain in LEGITIMATE_DOMAINS:
            # Simple similarity check: contains brand name with numbers
            brand_name = legit_domain.split('.')[0]
            if brand_name.replace('o', '0').replace('l', '1') in domain and domain != legit_domain:
                detected.append(f"{domain} (lookalike of {legit_domain})")
            # Check for extra characters
            elif brand_name in domain and domain != legit_domain and len(domain) <= len(legit_domain) + 5:
                detected.append(f"{domain} (similar to {legit_domain})")
    
    return len(detected) > 0, detected


def check_urgency_language(text: str) -> Tuple[bool, List[str]]:
    """
    Detect high-pressure urgency tactics
    
    Why this matters: Phishing emails create artificial urgency to
    bypass victim's critical thinking (social engineering principle).
    
    Args:
        text: Email body
        
    Returns:
        Tuple of (is_detected, list_of_urgency_phrases)
    """
    text_lower = text.lower()
    detected = [keyword for keyword in URGENCY_KEYWORDS if keyword in text_lower]
    return len(detected) > 0, detected


def check_generic_greeting(text: str) -> bool:
    """
    Check for lack of personalization
    
    Why this matters: Legitimate companies use personalized greetings.
    Mass phishing campaigns use generic greetings.
    
    Args:
        text: Email body
        
    Returns:
        True if generic greeting detected
    """
    text_lower = text.lower()
    return any(greeting in text_lower for greeting in GENERIC_GREETINGS)


def check_phishing_keywords(text: str) -> Tuple[bool, List[str]]:
    """
    Scan for common phishing-related phrases
    
    Why this matters: Credential phishing follows predictable patterns
    (account verification, payment updates, etc.)
    
    Args:
        text: Email body
        
    Returns:
        Tuple of (is_detected, list_of_detected_keywords)
    """
    text_lower = text.lower()
    detected = [keyword for keyword in PHISHING_KEYWORDS if keyword in text_lower]
    return len(detected) > 0, detected


def check_sender_mismatch(headers: str, body: str) -> bool:
    """
    Detect sender spoofing attempts
    
    Why this matters: Email From header can be spoofed. Check if claimed
    sender domain matches any URLs in body (brand impersonation).
    
    Args:
        headers: Email headers
        body: Email body
        
    Returns:
        True if potential spoofing detected
    """
    sender_domain = extract_sender_domain(headers)
    if not sender_domain:
        return False
    
    # Extract domains from body URLs
    urls = extract_urls(body)
    body_domains = [urlparse(url).netloc.lower() for url in urls]
    
    # If sender claims to be from a brand but links to different domain
    for legit_domain in LEGITIMATE_DOMAINS:
        if legit_domain in sender_domain:
            # Check if body URLs don't match
            if body_domains and not any(legit_domain in bd for bd in body_domains):
                return True
    
    return False


# ============================================================================
# LLM INTEGRATION (Mockable)
# ============================================================================

def generate_llm_prompt(email_data: Dict) -> str:
    """
    Generate prompt for LLM-based email analysis
    
    This prompt is engineered to extract:
    - Contextual understanding beyond keyword matching
    - Social engineering tactics identification
    - Confidence scoring with reasoning
    
    Args:
        email_data: Dictionary with headers and body
        
    Returns:
        Formatted prompt string
    """
    prompt = f"""You are a cybersecurity expert analyzing an email for phishing indicators.

Email Headers:
{email_data.get('headers', 'N/A')}

Email Body:
{email_data.get('body', 'N/A')}

Analyze this email and provide:
1. Classification: benign, suspicious, or likely_phishing
2. Confidence score (0-100)
3. Social engineering tactics used (if any)
4. Brief explanation of your reasoning
5. Recommended action for SOC analyst

Focus on:
- Sender legitimacy and domain reputation
- Language tone (urgency, fear, reward)
- Request type (credentials, payment info, clicking links)
- Content quality (grammar, formatting)
- Contextual anomalies

Respond in JSON format:
{{
    "classification": "benign|suspicious|likely_phishing",
    "confidence": 85,
    "tactics": ["urgency", "authority impersonation"],
    "explanation": "Brief explanation here",
    "action": "Recommended action"
}}
"""
    return prompt


def call_llm_analysis(email_data: Dict) -> Dict:
    """
    Call LLM API for advanced email analysis (MOCKABLE)
    
    In production, this would integrate with:
    - OpenAI GPT-4
    - Azure OpenAI Service
    - Local models (Llama, Mistral)
    
    For portfolio demo, returns realistic mock response.
    
    Args:
        email_data: Email components
        
    Returns:
        LLM analysis results
    """
    # MOCK IMPLEMENTATION
    # Replace this with actual API call in production:
    #
    # import openai
    # response = openai.ChatCompletion.create(
    #     model="gpt-4",
    #     messages=[{"role": "user", "content": generate_llm_prompt(email_data)}],
    #     temperature=0.3
    # )
    # return json.loads(response.choices[0].message.content)
    
    # Mock response based on simple heuristics
    body_lower = email_data.get('body', '').lower()
    
    # Simulate LLM decision logic
    if any(word in body_lower for word in ['urgent', 'verify', 'suspended', 'click here']):
        return {
            "classification": "likely_phishing",
            "confidence": 88,
            "tactics": ["urgency", "fear appeal", "authority impersonation"],
            "explanation": "Email exhibits multiple social engineering tactics including urgency pressure and account threat. Language patterns consistent with credential phishing campaigns.",
            "action": "BLOCK sender domain, quarantine email, notify user of attempted phishing"
        }
    elif any(word in body_lower for word in ['invoice', 'payment', 'attached']):
        return {
            "classification": "suspicious",
            "confidence": 65,
            "tactics": ["business email compromise potential"],
            "explanation": "Email references financial transaction. Verify sender authenticity before acting. Could be legitimate or BEC attempt.",
            "action": "Verify sender through alternate channel (phone call), scan attachments in sandbox"
        }
    else:
        return {
            "classification": "benign",
            "confidence": 75,
            "tactics": [],
            "explanation": "No significant phishing indicators detected. Email appears to be legitimate communication.",
            "action": "Deliver to inbox, no further action required"
        }


# ============================================================================
# MAIN ANALYSIS FUNCTION
# ============================================================================

def analyze_email(email_data: Dict) -> Dict:
    """
    Comprehensive email security analysis combining rule-based and AI detection
    
    Analysis Pipeline:
    1. Extract features (URLs, sender, content)
    2. Apply rule-based checks (7 detection methods)
    3. Calculate rule-based risk score
    4. Call LLM for contextual analysis
    5. Combine scores and generate report
    
    Args:
        email_data: Dictionary containing:
            - headers: Email headers (From, Subject, etc.)
            - body: Email body text
            - metadata: Optional additional context
            
    Returns:
        Comprehensive analysis report with:
        - risk_score: 0-100 severity rating
        - classification: benign/suspicious/likely_phishing
        - indicators: List of detected threats
        - explanation: Human-readable summary
        - recommended_action: Next steps for analyst
    """
    headers = email_data.get('headers', '')
    body = email_data.get('body', '')
    
    # Initialize detection results
    indicators = []
    risk_score = 0
    
    # ========================================================================
    # RULE-BASED DETECTION (7 checks)
    # ========================================================================
    
    # 1. URL Shortener Detection
    urls = extract_urls(body + ' ' + headers)
    shorteners_found, shortener_list = check_url_shorteners(urls)
    if shorteners_found:
        indicators.append(f"URL shortener detected: {', '.join(shortener_list)}")
        risk_score += 15
    
    # 2. Suspicious TLD Check
    suspicious_tld_found, tld_list = check_suspicious_tlds(urls)
    if suspicious_tld_found:
        indicators.append(f"Suspicious TLD: {', '.join(tld_list)}")
        risk_score += 20
    
    # 3. Lookalike Domain Detection
    lookalike_found, lookalike_list = check_lookalike_domains(urls)
    if lookalike_found:
        indicators.append(f"Lookalike domain: {', '.join(lookalike_list)}")
        risk_score += 25
    
    # 4. Urgency Language Check
    urgency_found, urgency_list = check_urgency_language(body)
    if urgency_found:
        indicators.append(f"Urgency language: '{', '.join(urgency_list[:2])}'")
        risk_score += 10
    
    # 5. Generic Greeting Check
    if check_generic_greeting(body):
        indicators.append("Generic greeting detected (lack of personalization)")
        risk_score += 8
    
    # 6. Phishing Keyword Detection
    phishing_keywords_found, keyword_list = check_phishing_keywords(body)
    if phishing_keywords_found:
        indicators.append(f"Phishing keywords: '{', '.join(keyword_list[:2])}'")
        risk_score += 12
    
    # 7. Sender Spoofing Check
    if check_sender_mismatch(headers, body):
        indicators.append("Sender/content domain mismatch (potential spoofing)")
        risk_score += 20
    
    # ========================================================================
    # LLM ANALYSIS (Contextual Understanding)
    # ========================================================================
    
    llm_result = call_llm_analysis(email_data)
    
    # Combine LLM confidence with rule-based score (weighted average)
    # Rule-based: 60% weight, LLM: 40% weight
    combined_score = int((risk_score * 0.6) + (llm_result['confidence'] * 0.4))
    
    # Ensure score stays within 0-100 range
    final_risk_score = min(100, combined_score)
    
    # ========================================================================
    # CLASSIFICATION DETERMINATION
    # ========================================================================
    
    if final_risk_score <= 30:
        classification = "benign"
        priority = "LOW"
    elif final_risk_score <= 60:
        classification = "suspicious"
        priority = "MEDIUM"
    else:
        classification = "likely_phishing"
        priority = "HIGH"
    
    # ========================================================================
    # GENERATE EXPLANATION AND RECOMMENDATIONS
    # ========================================================================
    
    if not indicators:
        explanation = "No significant phishing indicators detected. Email appears legitimate based on automated analysis."
        recommended_action = "✅ DELIVER to inbox. No further action required."
    else:
        explanation = f"Detected {len(indicators)} security indicator(s). {llm_result['explanation']}"
        recommended_action = llm_result['action']
    
    # Add tactical information for analyst training
    if llm_result['tactics']:
        explanation += f" Social engineering tactics: {', '.join(llm_result['tactics'])}."
    
    # ========================================================================
    # RETURN COMPREHENSIVE REPORT
    # ========================================================================
    
    return {
        "risk_score": final_risk_score,
        "classification": classification,
        "priority": priority,
        "indicators": indicators if indicators else ["No threats detected"],
        "explanation": explanation,
        "recommended_action": recommended_action,
        "llm_confidence": llm_result['confidence'],
        "detected_urls": urls[:5],  # Limit to first 5 URLs
        "sender_domain": extract_sender_domain(headers)
    }
