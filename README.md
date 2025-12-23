# AI-Powered Phishing Email Triage System

## 🎯 Project Overview

A production-ready web application that automates initial phishing email analysis for Security Operations Centers (SOCs). This tool demonstrates cybersecurity analysis capabilities, threat detection logic, and modern full-stack development skills.

## 🔒 Security Use Case

### Problem Statement
SOC analysts receive hundreds of reported phishing emails daily. Manual triage is:
- **Time-consuming**: 5-10 minutes per email
- **Inconsistent**: Varies by analyst experience
- **Error-prone**: Fatigue leads to missed indicators

### Solution
This tool provides:
- **Instant triage**: Analyze emails in <5 seconds
- **Consistent detection**: Rule-based + AI-powered analysis
- **Prioritization**: Risk scores help analysts focus on critical threats
- **Training aid**: Explanations educate junior analysts

### SOC Workflow Integration
```
User Reports Email → Phishing Triage Tool → Risk Classification
                                              ↓
                      Low Risk ← Automated Response
                      Medium Risk → Analyst Review Queue
                      High Risk → Immediate Incident Response
```

## 🏗️ Architecture

### Tech Stack
- **Frontend**: React 18 + Vite, TailwindCSS
- **Backend**: Python Flask + Flask-CORS
- **Analysis**: Rule-based detection + LLM classification (GPT-4 mockable)
- **Deployment**: Docker-ready, cloud-agnostic

### System Design
```
┌─────────────┐      HTTP POST      ┌──────────────┐
│   React     │ ───────────────────→ │ Flask API    │
│   Frontend  │ ←─────────────────── │   /analyze   │
└─────────────┘      JSON Response   └──────────────┘
                                            ↓
                                     ┌──────────────┐
                                     │ Rule Engine  │
                                     │ • URL checks │
                                     │ • TLD scan   │
                                     │ • Language   │
                                     └──────────────┘
                                            ↓
                                     ┌──────────────┐
                                     │ LLM Analysis │
                                     │ (Mock/Real)  │
                                     └──────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.9+
- pip

### Installation

1. **Clone repository**
```bash
cd phishing-triage-app
```

2. **Setup Backend**
```bash
cd backend
pip install -r requirements.txt
python app.py
# Backend runs on http://localhost:5000
```

3. **Setup Frontend** (new terminal)
```bash
cd frontend
npm install
npm run dev
# Frontend runs on http://localhost:5173
```

4. **Access Application**
Open browser: `http://localhost:5173`

## 🧪 Testing the Application

### Example 1: Benign Email
Paste this into the app:
```
From: notifications@linkedin.com
Subject: You appeared in 5 searches this week
Body: Hi John, Your profile was viewed by recruiters at Microsoft...
```
**Expected**: Low risk score, benign classification

### Example 2: Phishing Email
```
From: security@paypa1-verify.com
Subject: URGENT: Verify your account immediately
Body: Your PayPal account will be suspended. Click here: http://bit.ly/xyz123
```
**Expected**: High risk score, multiple indicators detected

## 🔍 Detection Capabilities

### Rule-Based Indicators (7 checks)
1. **URL Shorteners**: bit.ly, tinyurl.com, goo.gl
2. **Suspicious TLDs**: .tk, .ml, .ga, .xyz, .top
3. **Lookalike Domains**: paypa1, g00gle, micros0ft
4. **Urgent Language**: "immediately", "verify now", "suspend"
5. **Missing Personalization**: Generic greetings
6. **Spoofed Sender**: Domain/From field mismatch
7. **Credential Phishing**: "confirm password", "update billing"

### LLM Analysis (Mockable)
- **Contextual understanding**: Detects social engineering tactics
- **Explanation generation**: Human-readable threat summaries
- **Action recommendations**: Specific next steps for analysts

## 📊 Output Format

### API Response Structure
```json
{
  "risk_score": 85,
  "classification": "likely_phishing",
  "indicators": [
    "URL shortener detected: bit.ly",
    "Suspicious TLD: .tk",
    "Urgent language: 'immediately'",
    "Generic greeting detected"
  ],
  "explanation": "This email exhibits multiple phishing characteristics...",
  "recommended_action": "BLOCK sender, quarantine email, investigate URLs",
  "analysis_time_ms": 234
}
```

### Risk Score Interpretation
- **0-30**: Benign (auto-approve)
- **31-60**: Suspicious (analyst review)
- **61-100**: Likely phishing (immediate action)

## 🎓 Skills Demonstrated

### Cybersecurity
- ✅ Threat intelligence (phishing indicators)
- ✅ Security automation
- ✅ Risk scoring methodologies
- ✅ Incident response workflows
- ✅ MITRE ATT&CK techniques (T1566 - Phishing)

### Software Engineering
- ✅ RESTful API design
- ✅ Frontend/backend integration
- ✅ Error handling & validation
- ✅ Code documentation
- ✅ Production-ready patterns

## 🔧 Customization

### Add Real LLM Integration
Replace mock LLM in `backend/analysis_engine.py`:
```python
def call_llm_analysis(email_data):
    import openai
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": generate_llm_prompt(email_data)}]
    )
    return response.choices[0].message.content
```

### Add Database Logging
Track analysis history for incident correlation:
```python
# In backend/app.py
from flask_sqlalchemy import SQLAlchemy
db.session.add(AnalysisLog(email_hash, risk_score, timestamp))
```

## 📝 Interview Talking Points

### Technical Decision Rationale
1. **Why Flask over FastAPI?** Simpler for portfolio projects, easier deployment
2. **Why rule-based + LLM?** Hybrid approach: fast rules catch obvious threats, LLM handles sophisticated attacks
3. **Why risk scores?** Enables prioritization in high-volume environments

### SOC Integration Discussion
- **SOAR Integration**: API can be called by Splunk Phantom, Palo Alto Cortex XSOAR
- **SIEM Enrichment**: Send results to Splunk/Elastic for correlation
- **Email Gateway**: Integrate with Proofpoint/Mimecast for real-time filtering
- **Metrics**: Track false positive rate, analyst time saved, threats caught

## 🛡️ Security Considerations

### Current Implementation
- ✅ Input validation (email format checks)
- ✅ CORS configuration for API security
- ✅ No sensitive data storage
- ✅ Rate limiting ready (commented in code)

### Production Enhancements
- [ ] Authentication (API keys, OAuth)
- [ ] HTTPS enforcement
- [ ] Input sanitization for XSS prevention
- [ ] Rate limiting (prevent abuse)
- [ ] Audit logging (compliance)

## 📚 Further Development

### Phase 2 Features
- [ ] User authentication (analyst login)
- [ ] Historical analysis dashboard
- [ ] Threat intelligence feed integration (AbuseIPDB, VirusTotal)
- [ ] Automated URL sandbox detonation
- [ ] Slack/Teams notifications for high-risk emails

### Enterprise Features
- [ ] Multi-tenant support
- [ ] Custom rule creation UI
- [ ] ML model training on labeled dataset
- [ ] API rate limiting & quotas
- [ ] Compliance reporting (GDPR, SOC2)

## 📄 License
MIT License - Free for portfolio and educational use

## 👤 Author
Built to demonstrate cybersecurity analysis and full-stack development skills for Security Analyst / SOC positions.

## 🤝 Contributing
This is a portfolio project, but suggestions welcome via issues/PRs!

---

**Note**: The LLM integration is mocked by default. For production use, integrate with OpenAI API, Azure OpenAI, or local models (Llama, Mistral).
