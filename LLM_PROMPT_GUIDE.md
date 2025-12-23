# LLM Prompt Engineering for Phishing Detection

## 🎯 Prompt Design Strategy

### Objectives
1. **Accurate Classification**: Distinguish benign, suspicious, and malicious emails
2. **Explainability**: Provide clear reasoning for analysts
3. **Consistency**: Maintain uniform detection standards
4. **Training Value**: Generate educational explanations

---

## 📝 Base Prompt Template

```python
def generate_llm_prompt(email_data: Dict) -> str:
    """
    Generate optimized prompt for phishing detection LLM
    
    Key components:
    1. Role definition (cybersecurity expert)
    2. Context (email headers + body)
    3. Task specification (classify + explain)
    4. Output format (structured JSON)
    5. Focus areas (specific indicators to check)
    """
    
    prompt = f"""You are a cybersecurity expert specializing in phishing detection and email security analysis.

**TASK**: Analyze the following email for phishing indicators and social engineering tactics.

**EMAIL HEADERS**:
{email_data.get('headers', 'N/A')}

**EMAIL BODY**:
{email_data.get('body', 'N/A')}

**ANALYSIS REQUIREMENTS**:

1. **Sender Legitimacy**:
   - Check domain reputation and alignment with claimed sender
   - Identify spoofing attempts or lookalike domains
   - Assess email authentication (if headers available)

2. **Social Engineering Tactics**:
   - Urgency/fear tactics ("account will be suspended")
   - Authority impersonation (pretending to be IT/security)
   - Reward/curiosity appeals ("you've won", "unexpected refund")
   - Scarcity pressure ("limited time offer")

3. **Content Analysis**:
   - Language quality (grammar, spelling, professionalism)
   - Personalization level (generic vs. targeted)
   - Request type (credentials, payment info, file downloads)
   - Presence of suspicious links or attachments

4. **Behavioral Indicators**:
   - Requests that bypass normal procedures
   - Unusual sender-recipient relationships
   - Mismatched link text vs. actual URL
   - Unexpected file attachments

**OUTPUT FORMAT** (respond in valid JSON):
{{
    "classification": "benign|suspicious|likely_phishing",
    "confidence": 0-100,
    "tactics": ["tactic1", "tactic2"],
    "explanation": "2-3 sentence summary of analysis",
    "action": "Recommended SOC analyst action"
}}

**CLASSIFICATION GUIDELINES**:
- **benign**: Legitimate communication, no indicators
- **suspicious**: Some red flags, requires analyst review
- **likely_phishing**: Multiple strong indicators, high threat

Provide your analysis now:
"""
    
    return prompt
```

---

## 🎨 Prompt Variations by Use Case

### 1. High-Accuracy Mode (Production)
```python
prompt_suffix = """
**CRITICAL INSTRUCTIONS**:
- Be conservative: When uncertain, classify as "suspicious" not "benign"
- Prioritize false positives over false negatives (better safe than sorry)
- Focus on high-confidence indicators
- If classification is unclear, recommend analyst review

Confidence threshold guidelines:
- 90-100: Extremely confident
- 70-89: Confident
- 50-69: Moderate confidence (use "suspicious")
- <50: Low confidence (recommend manual review)
"""
```

### 2. Training Mode (Analyst Education)
```python
prompt_suffix = """
**EDUCATIONAL FOCUS**:
- Explain each indicator in detail for junior analyst learning
- Reference MITRE ATT&CK techniques where applicable
- Compare to known phishing campaign patterns
- Suggest follow-up investigation steps

Include in response:
- MITRE technique IDs (e.g., T1566.002 - Spearphishing Link)
- Real-world campaign similarities
- Investigation questions for analyst
"""
```

### 3. Quick Triage Mode (High Volume)
```python
prompt_suffix = """
**SPEED PRIORITY**:
- Focus on most critical indicators only
- Binary decision: Safe or Risky
- Minimal explanation (1 sentence)
- Fast classification for initial filtering

Response should be concise for rapid processing.
"""
```

---

## 🔧 Advanced Prompt Engineering Techniques

### Chain-of-Thought Reasoning
```python
prompt_addition = """
**REASONING PROCESS**:
Before providing final classification, walk through your analysis:

Step 1: Examine sender domain and headers
Observation: [what you notice]

Step 2: Analyze content for social engineering
Observation: [tactics identified]

Step 3: Check technical indicators
Observation: [URLs, attachments, etc.]

Step 4: Assess overall risk
Final Classification: [with confidence]
"""
```

### Few-Shot Learning Examples
```python
examples = """
**EXAMPLE 1** (Benign):
Email: "Hi Sarah, here's the Q4 report you requested. Best, Mike"
Classification: benign
Reasoning: Personalized, expected communication, no urgency

**EXAMPLE 2** (Phishing):
Email: "Dear Customer, verify account now: http://bit.ly/secure"
Classification: likely_phishing
Reasoning: Generic greeting, URL shortener, urgency, impersonation

**EXAMPLE 3** (Suspicious):
Email: "Invoice attached for $5,000. Please review."
Classification: suspicious
Reasoning: Unexpected invoice, requires verification of sender

Now analyze the following email:
"""
```

### Contextual Enrichment
```python
context = """
**CONTEXT INFORMATION**:
- User role: {user_role}
- Expected senders: {whitelist_domains}
- Recent phishing campaigns: {current_threats}
- Company policies: {security_policies}

Consider this context when assessing legitimacy.
"""
```

---

## 🎯 Example LLM Responses

### Example 1: Obvious Phishing
**Input**:
```
From: security@paypa1-verify.com
Subject: URGENT: Account Suspended
Body: Click here immediately to restore access: http://bit.ly/restore123
```

**Expected LLM Response**:
```json
{
    "classification": "likely_phishing",
    "confidence": 95,
    "tactics": [
        "urgency",
        "fear appeal",
        "authority impersonation",
        "URL shortener obfuscation"
    ],
    "explanation": "Email exhibits classic credential phishing patterns: typosquatting domain (paypa1 vs paypal), urgent language to bypass critical thinking, URL shortener to hide malicious destination. Multiple high-confidence indicators align with known PayPal phishing campaigns.",
    "action": "IMMEDIATE ACTION: Block sender domain, quarantine email, add bit.ly URL to threat intel feed, notify user this is phishing, investigate if user clicked link"
}
```

### Example 2: Legitimate Email
**Input**:
```
From: notifications@linkedin.com
Subject: John, you appeared in 5 searches
Body: Hi John, Your profile was viewed by recruiters at Microsoft this week.
```

**Expected LLM Response**:
```json
{
    "classification": "benign",
    "confidence": 85,
    "tactics": [],
    "explanation": "Legitimate LinkedIn notification. Sender domain is authentic, content is personalized with user's name, no urgency or suspicious requests. Typical automated notification pattern from verified service.",
    "action": "DELIVER: Allow email to inbox. No further action required. Standard legitimate notification."
}
```

### Example 3: Suspicious Business Email
**Input**:
```
From: ceo@company-partner.biz
Subject: Wire Transfer Request
Body: Please process urgent wire transfer of $50,000 to account below...
```

**Expected LLM Response**:
```json
{
    "classification": "suspicious",
    "confidence": 78,
    "tactics": [
        "authority impersonation",
        "urgency",
        "financial request"
    ],
    "explanation": "Potential Business Email Compromise (BEC). Email requests financial transaction with urgency from supposed executive. Domain may be lookalike. Financial requests via email violate standard procedures.",
    "action": "HOLD FOR REVIEW: Do NOT process payment. Verify sender identity through separate communication channel (phone call to known number). Check if domain is legitimate. Escalate to fraud team if sender cannot be verified."
}
```

---

## 🔍 Prompt Optimization Tips

### 1. Specify Output Format Strictly
- Use JSON schema validation
- Provide enum values for classification
- Define confidence ranges clearly

### 2. Balance Context vs. Token Efficiency
- Include only relevant header fields
- Truncate very long emails (first 1000 chars)
- Summarize repetitive content

### 3. Handle Edge Cases
```python
# Empty email
if not email_data.get('body'):
    prompt += "\n**NOTE**: Email body is empty. Focus on header analysis only."

# Very long email
if len(email_data['body']) > 2000:
    prompt += "\n**NOTE**: Email body truncated. Full analysis may require complete text."

# Multiple languages
prompt += "\n**NOTE**: Email may contain non-English text. Consider cultural communication patterns."
```

### 4. Iterative Refinement
- Log LLM responses
- Track false positives/negatives
- Update prompt based on errors
- A/B test prompt variations

---

## 🚀 Integration with Real LLM APIs

### OpenAI GPT-4
```python
import openai

def call_openai_analysis(email_data):
    prompt = generate_llm_prompt(email_data)
    
    response = openai.ChatCompletion.create(
        model="gpt-4-turbo-preview",
        messages=[
            {
                "role": "system",
                "content": "You are a cybersecurity expert specializing in phishing detection."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,  # Low temperature for consistent analysis
        max_tokens=500,
        response_format={"type": "json_object"}  # Force JSON output
    )
    
    return json.loads(response.choices[0].message.content)
```

### Anthropic Claude
```python
import anthropic

def call_claude_analysis(email_data):
    prompt = generate_llm_prompt(email_data)
    
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    
    response = client.messages.create(
        model="claude-3-opus-20240229",
        max_tokens=500,
        temperature=0.3,
        system="You are a cybersecurity expert. Always respond in valid JSON format.",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return json.loads(response.content[0].text)
```

### Local Models (Llama, Mistral)
```python
from transformers import pipeline

def call_local_llm_analysis(email_data):
    prompt = generate_llm_prompt(email_data)
    
    classifier = pipeline(
        "text-generation",
        model="mistralai/Mistral-7B-Instruct-v0.2",
        device=0  # GPU
    )
    
    response = classifier(
        prompt,
        max_new_tokens=500,
        temperature=0.3
    )
    
    return json.loads(response[0]['generated_text'])
```

---

## 📊 Prompt Performance Metrics

### Measure These KPIs
1. **Classification Accuracy**: % correct classifications
2. **Confidence Calibration**: Does 90% confidence = 90% accuracy?
3. **Response Time**: Latency for analysis
4. **Token Usage**: Cost per analysis
5. **False Positive Rate**: Benign emails marked as phishing
6. **False Negative Rate**: Phishing emails marked as benign

### Optimization Strategies
- **Reduce tokens**: Shorten prompt while maintaining accuracy
- **Batch processing**: Analyze multiple emails in one call
- **Caching**: Store analyses for duplicate emails
- **Fallback rules**: Use rules-only if LLM unavailable

---

This prompt engineering guide ensures the LLM provides accurate, explainable, and actionable phishing detection results for SOC analysts.
