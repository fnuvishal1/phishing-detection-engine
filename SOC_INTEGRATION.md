# SOC Integration Guide

## 🎯 Overview

This guide explains how to integrate the Phishing Email Triage System into existing Security Operations Center (SOC) workflows and security infrastructure.

---

## 🏗️ Integration Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      EMAIL SECURITY GATEWAY                      │
│            (Proofpoint, Mimecast, Microsoft Defender)           │
└────────────────────────────┬────────────────────────────────────┘
                             │ Suspicious Email Forwarded
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                    PHISHING TRIAGE API                          │
│                    POST /api/analyze                            │
└────────────────────────────┬────────────────────────────────────┘
                             │ Risk Score + Indicators
                             ↓
                    ┌────────┴────────┐
                    │                 │
         Low Risk ←─┤   Risk-Based   ├─→ High Risk
                    │   Routing       │
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ↓                    ↓                    ↓
┌───────────────┐   ┌────────────────┐   ┌──────────────┐
│ Auto-Deliver  │   │  Analyst Queue │   │   SOAR       │
│   to Inbox    │   │  (SIEM/Ticket) │   │  Playbook    │
└───────────────┘   └────────────────┘   └──────────────┘
                            │                     │
                            └──────────┬──────────┘
                                       ↓
                            ┌──────────────────┐
                            │   Case Mgmt      │
                            │ (TheHive, JIRA)  │
                            └──────────────────┘
```

---

## 🔌 Integration Methods

### 1. API Integration (Recommended)

**Use Case**: Real-time analysis for security tools

**Implementation**:
```python
import requests

def analyze_suspicious_email(email_headers, email_body):
    """
    Send email to triage API and get risk assessment
    """
    api_endpoint = "https://phishing-triage.company.com/api/analyze"
    
    payload = {
        "headers": email_headers,
        "body": email_body,
        "metadata": {
            "reported_by": "security@company.com",
            "timestamp": "2024-01-15T10:30:00Z",
            "source": "email_gateway"
        }
    }
    
    response = requests.post(
        api_endpoint,
        json=payload,
        headers={"Authorization": f"Bearer {API_KEY}"},
        timeout=10
    )
    
    return response.json()

# Example usage
result = analyze_suspicious_email(
    "From: phishing@bad.com\nSubject: Urgent",
    "Click here to verify account..."
)

if result['risk_score'] >= 70:
    # High risk - trigger incident response
    create_security_incident(result)
elif result['risk_score'] >= 40:
    # Medium risk - queue for analyst
    create_analyst_ticket(result)
else:
    # Low risk - log and deliver
    log_analysis(result)
```

---

### 2. SOAR Integration (Security Orchestration)

#### Splunk SOAR (Phantom)

**Custom App Integration**:
```python
# phantom_phishing_triage_app.py
from phantom.base_connector import BaseConnector
import requests

class PhishingTriageConnector(BaseConnector):
    
    def _handle_analyze_email(self, param):
        """Action: Analyze email for phishing"""
        
        config = self.get_config()
        api_url = config['api_url']
        
        # Extract email data from Phantom
        email_data = {
            "headers": param.get('headers'),
            "body": param.get('body')
        }
        
        # Call triage API
        response = requests.post(
            f"{api_url}/api/analyze",
            json=email_data,
            timeout=30
        )
        
        result = response.json()
        
        # Add to Phantom action results
        self.save_progress(f"Risk Score: {result['risk_score']}")
        
        return self.set_status_save_progress(
            phantom.APP_SUCCESS,
            "Email analyzed successfully",
            result
        )
```

**Playbook Example**:
```yaml
# Phishing Response Playbook
name: "Automated Phishing Triage"
trigger: "Email reported as suspicious"

actions:
  - name: "Analyze Email"
    app: "Phishing Triage"
    action: "analyze_email"
    parameters:
      headers: "{{ container.data.headers }}"
      body: "{{ container.data.body }}"
    
  - name: "Route by Risk"
    type: "decision"
    conditions:
      - if: "{{ analyze_email.risk_score >= 70 }}"
        then:
          - action: "Block Sender"
            app: "Microsoft 365"
          - action: "Create High Priority Ticket"
            app: "ServiceNow"
          - action: "Notify Security Team"
            app: "Slack"
      
      - elif: "{{ analyze_email.risk_score >= 40 }}"
        then:
          - action: "Create Medium Priority Ticket"
            app: "ServiceNow"
      
      - else:
          - action: "Log and Monitor"
            app: "Splunk"
```

#### Palo Alto Cortex XSOAR

**Integration Script**:
```python
# XSOAR Integration
import demistomock as demisto
from CommonServerPython import *

def analyze_phishing_email(args):
    """
    Analyze email using Phishing Triage API
    """
    api_url = demisto.params().get('api_url')
    api_key = demisto.params().get('api_key')
    
    email_data = {
        'headers': args.get('headers'),
        'body': args.get('body')
    }
    
    response = requests.post(
        f"{api_url}/api/analyze",
        json=email_data,
        headers={'Authorization': f'Bearer {api_key}'}
    )
    
    result = response.json()
    
    # Create XSOAR context
    context = {
        'PhishingTriage': {
            'RiskScore': result['risk_score'],
            'Classification': result['classification'],
            'Indicators': result['indicators']
        }
    }
    
    # Create human-readable output
    markdown = f"""
    ## Phishing Analysis Results
    
    **Risk Score**: {result['risk_score']}/100
    **Classification**: {result['classification']}
    
    ### Detected Indicators:
    {chr(10).join(f"- {ind}" for ind in result['indicators'])}
    
    ### Recommended Action:
    {result['recommended_action']}
    """
    
    return CommandResults(
        outputs=context,
        readable_output=markdown,
        raw_response=result
    )

if __name__ in ['__main__', 'builtin', 'builtins']:
    return_results(analyze_phishing_email(demisto.args()))
```

---

### 3. SIEM Integration

#### Splunk Integration

**Custom Alert Action**:
```python
# bin/phishing_triage.py
import sys
import json
import requests
from splunk.clilib import cli_common as cli

def analyze_email(email_data):
    """Call Phishing Triage API"""
    api_url = "https://phishing-triage.company.com/api/analyze"
    
    response = requests.post(api_url, json=email_data)
    return response.json()

if __name__ == "__main__":
    # Get alert payload from Splunk
    payload = json.loads(sys.stdin.read())
    
    email_data = {
        'headers': payload['result']['email_headers'],
        'body': payload['result']['email_body']
    }
    
    # Analyze email
    result = analyze_email(email_data)
    
    # Write back to Splunk
    if result['risk_score'] >= 70:
        # Create notable event
        print(json.dumps({
            'action': 'create_notable',
            'severity': 'high',
            'title': f"High-Risk Phishing Detected: {result['risk_score']}",
            'description': result['explanation']
        }))
```

**Splunk Query**:
```spl
index=email sourcetype=email:suspicious
| eval api_url="https://phishing-triage.company.com/api/analyze"
| phishing_triage email_headers email_body
| eval risk_level=case(
    risk_score >= 70, "HIGH",
    risk_score >= 40, "MEDIUM",
    1=1, "LOW"
  )
| stats count by risk_level, classification
```

#### Elastic Security (SIEM)

**Webhook Integration**:
```yaml
# Detection Rule
rule:
  name: "Analyze Suspicious Emails"
  type: "query"
  query: "event.category:email AND email.subject:*urgent*"
  
  actions:
    - webhook:
        url: "https://phishing-triage.company.com/api/analyze"
        method: POST
        body: |
          {
            "headers": "{{email.headers}}",
            "body": "{{email.body}}"
          }
        
    - index:
        index: "phishing-analysis"
        document:
          risk_score: "{{webhook.response.risk_score}}"
          classification: "{{webhook.response.classification}}"
```

---

### 4. Email Gateway Integration

#### Microsoft Defender for Office 365

**Power Automate Flow**:
```yaml
trigger:
  type: "When email is flagged by user"
  
actions:
  - name: "Get Email Content"
    type: "Office365.GetEmail"
    
  - name: "Analyze Email"
    type: "HTTP"
    method: POST
    url: "https://phishing-triage.company.com/api/analyze"
    body:
      headers: "@{triggerBody()?['InternetMessageHeaders']}"
      body: "@{triggerBody()?['Body']}"
    
  - name: "Take Action Based on Risk"
    type: "Condition"
    condition: "@greater(body('Analyze_Email')?['risk_score'], 70)"
    
    if_yes:
      - name: "Delete Email"
        type: "Office365.DeleteEmail"
      - name: "Notify User"
        type: "Office365.SendEmail"
        to: "@{triggerBody()?['From']}"
        subject: "Phishing Email Detected and Removed"
    
    if_no:
      - name: "Release Email"
        type: "Office365.ReleaseFromQuarantine"
```

#### Proofpoint TAP Integration

**API Webhook**:
```python
from flask import Flask, request
import requests

app = Flask(__name__)

@app.route('/proofpoint-webhook', methods=['POST'])
def proofpoint_callback():
    """
    Receive Proofpoint TAP callback for suspicious emails
    """
    data = request.json
    
    for threat in data.get('threatsInfoMap', []):
        email_data = {
            'headers': threat.get('messageHeaders'),
            'body': threat.get('messageBody'),
            'metadata': {
                'source': 'proofpoint',
                'threat_id': threat.get('threatID')
            }
        }
        
        # Analyze with our API
        result = requests.post(
            'https://phishing-triage.company.com/api/analyze',
            json=email_data
        ).json()
        
        # Take action based on risk
        if result['risk_score'] >= 80:
            # Block sender in Proofpoint
            block_sender(threat['sender'])
            
            # Create high-priority incident
            create_incident(result)
    
    return {'status': 'processed'}
```

---

## 📊 Metrics and Reporting

### SOC Dashboard Integration

**Grafana Dashboard JSON**:
```json
{
  "dashboard": {
    "title": "Phishing Triage Metrics",
    "panels": [
      {
        "title": "Risk Score Distribution",
        "type": "histogram",
        "targets": [
          {
            "query": "SELECT risk_score FROM phishing_analysis"
          }
        ]
      },
      {
        "title": "Classification Breakdown",
        "type": "pie",
        "targets": [
          {
            "query": "SELECT classification, COUNT(*) FROM phishing_analysis GROUP BY classification"
          }
        ]
      },
      {
        "title": "Top Indicators Detected",
        "type": "bar",
        "targets": [
          {
            "query": "SELECT indicator, COUNT(*) as count FROM indicators GROUP BY indicator ORDER BY count DESC LIMIT 10"
          }
        ]
      }
    ]
  }
}
```

### Key Performance Indicators (KPIs)

Track these metrics in your SOC:

1. **Efficiency Metrics**:
   - Average analysis time per email
   - Total emails analyzed per day
   - Analyst time saved (vs. manual triage)

2. **Accuracy Metrics**:
   - False positive rate (benign marked as phishing)
   - False negative rate (phishing marked as benign)
   - Analyst override rate

3. **Threat Metrics**:
   - Phishing emails blocked automatically
   - Top threat indicators detected
   - Campaign detection (similar emails)

4. **Business Impact**:
   - Cost savings (analyst hours * hourly rate)
   - User productivity impact
   - Security posture improvement

---

## 🔒 Security Considerations

### Authentication

**API Key Authentication**:
```python
# Backend: Protect API endpoints
from functools import wraps
from flask import request, jsonify

API_KEYS = {
    'soar_integration': 'key_abc123',
    'siem_integration': 'key_def456'
}

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if api_key not in API_KEYS.values():
            return jsonify({'error': 'Invalid API key'}), 401
        
        return f(*args, **kwargs)
    
    return decorated_function

@app.route('/api/analyze', methods=['POST'])
@require_api_key
def analyze_email_endpoint():
    # ... analysis logic
```

### Network Security

**Firewall Rules**:
```bash
# Allow only SOC infrastructure
iptables -A INPUT -p tcp --dport 5000 -s 10.0.1.0/24 -j ACCEPT  # SOAR server
iptables -A INPUT -p tcp --dport 5000 -s 10.0.2.0/24 -j ACCEPT  # SIEM server
iptables -A INPUT -p tcp --dport 5000 -j DROP  # Block all others
```

### Data Privacy

**Email Content Handling**:
- Don't store sensitive email content
- Log only metadata (sender, risk score)
- Encrypt data in transit (HTTPS only)
- Comply with GDPR/data retention policies

---

## 🎓 Training and Documentation

### Analyst Training Checklist

- [ ] Understanding risk score interpretation
- [ ] When to override automated decisions
- [ ] How to provide feedback for false positives
- [ ] Escalation procedures for high-risk emails
- [ ] Using explanations for investigation

### Runbook: Responding to High-Risk Alerts

1. **Alert Received**: High-risk email detected (score ≥ 70)
2. **Initial Review**: Read explanation and indicators
3. **Verification**: Check if sender is legitimate
4. **Containment**: Block sender if confirmed malicious
5. **Investigation**: Check if other users received similar emails
6. **Remediation**: Remove emails from all inboxes
7. **Documentation**: Update threat intelligence
8. **Communication**: Notify affected users

---

## 🚀 Next Steps

### Phase 1: Pilot (Weeks 1-2)
- Deploy API in dev environment
- Integrate with one SOAR playbook
- Test with historical phishing emails
- Train 2-3 analysts

### Phase 2: Limited Production (Weeks 3-4)
- Deploy to production with 10% email traffic
- Monitor false positive rate
- Collect analyst feedback
- Refine detection rules

### Phase 3: Full Deployment (Week 5+)
- Scale to 100% email traffic
- Integrate with all security tools
- Establish SLA metrics
- Continuous improvement process

---

This integration guide enables seamless incorporation of the Phishing Triage System into your existing SOC ecosystem, maximizing analyst efficiency and threat detection capabilities.
