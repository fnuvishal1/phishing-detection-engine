# Project Structure Documentation

## 📁 Complete Directory Layout

```
phishing-triage-app/
│
├── README.md                          # Main project documentation
├── EXAMPLES.md                        # Testing examples and use cases
├── DEPLOYMENT.md                      # Production deployment guide
├── PROJECT_STRUCTURE.md               # This file
│
├── backend/                           # Python Flask API
│   ├── app.py                        # Main Flask application
│   ├── analysis_engine.py            # Detection logic and rules
│   ├── requirements.txt              # Python dependencies
│   ├── .env.example                  # Environment configuration template
│   │
│   ├── tests/                        # Unit and integration tests
│   │   ├── test_analysis.py         # Test analysis engine
│   │   ├── test_api.py              # Test API endpoints
│   │   └── load_test.py             # Load testing script
│   │
│   └── logs/                         # Application logs (gitignored)
│       └── api.log
│
├── frontend/                          # React SPA
│   ├── package.json                  # Node dependencies
│   ├── vite.config.js               # Vite build configuration
│   ├── tailwind.config.js           # TailwindCSS configuration
│   ├── postcss.config.js            # PostCSS configuration
│   ├── index.html                   # HTML entry point
│   │
│   ├── src/                         # React source code
│   │   ├── main.jsx                # React entry point
│   │   ├── App.jsx                 # Main application component
│   │   ├── index.css               # Global styles
│   │   │
│   │   └── components/             # React components (future)
│   │       ├── EmailInput.jsx     # Email input form
│   │       ├── ResultDisplay.jsx  # Analysis results
│   │       └── RiskBadge.jsx      # Risk score visualization
│   │
│   └── dist/                       # Production build (gitignored)
│
├── docker/                           # Docker configuration
│   ├── docker-compose.yml          # Multi-container setup
│   ├── backend.Dockerfile          # Backend container
│   └── frontend.Dockerfile         # Frontend container
│
├── docs/                            # Additional documentation
│   ├── API.md                      # API specification
│   ├── ARCHITECTURE.md             # System architecture
│   └── CONTRIBUTING.md             # Contribution guidelines
│
└── .gitignore                       # Git ignore rules
```

---

## 🔍 File Purpose & Responsibilities

### Backend Files

#### `backend/app.py`
**Purpose**: Main Flask application server and API endpoints

**Responsibilities**:
- HTTP request handling
- Input validation
- Error handling
- API routing
- CORS configuration
- Logging setup

**Key Functions**:
- `health_check()` - Service health monitoring
- `analyze_email_endpoint()` - Main analysis endpoint
- `get_indicators()` - Return detection rules

**Code Snippet**:
```python
@app.route('/api/analyze', methods=['POST'])
def analyze_email_endpoint():
    # 1. Validate input
    # 2. Call analysis engine
    # 3. Return structured response
```

---

#### `backend/analysis_engine.py`
**Purpose**: Core security detection and analysis logic

**Responsibilities**:
- Rule-based phishing detection
- Feature extraction (URLs, domains, keywords)
- LLM integration (mockable)
- Risk score calculation
- Indicator aggregation

**Key Components**:

1. **Threat Intelligence Data**:
   - `URL_SHORTENERS` - Known shortening services
   - `SUSPICIOUS_TLDS` - High-risk domain extensions
   - `PHISHING_KEYWORDS` - Credential theft patterns
   - `URGENCY_KEYWORDS` - Social engineering tactics

2. **Detection Functions**:
   - `check_url_shorteners()` - Detect bit.ly, tinyurl, etc.
   - `check_suspicious_tlds()` - Scan for .xyz, .tk domains
   - `check_lookalike_domains()` - Typosquatting detection
   - `check_urgency_language()` - High-pressure tactics
   - `check_generic_greeting()` - Lack of personalization
   - `check_phishing_keywords()` - Credential phishing
   - `check_sender_mismatch()` - Spoofing detection

3. **LLM Integration**:
   - `generate_llm_prompt()` - Create analysis prompt
   - `call_llm_analysis()` - Get AI classification (mockable)

4. **Main Analysis**:
   - `analyze_email()` - Orchestrate all checks

**Flow**:
```
Email → Extract Features → Rule Checks → LLM Analysis → Risk Score → Report
```

---

#### `backend/requirements.txt`
**Purpose**: Python package dependencies

**Key Dependencies**:
- `Flask==3.0.0` - Web framework
- `flask-cors==4.0.0` - Cross-origin requests
- `gunicorn==21.2.0` - Production WSGI server

**Optional** (commented):
- `openai` - LLM integration
- `flask-sqlalchemy` - Database ORM
- `flask-limiter` - Rate limiting
- `redis` - Caching layer

---

### Frontend Files

#### `frontend/src/App.jsx`
**Purpose**: Main React application component

**Responsibilities**:
- User interface rendering
- Form state management
- API communication
- Result visualization
- Error handling

**Key Sections**:
1. **Input Form**:
   - Email headers textarea
   - Email body textarea
   - Example email templates
   - Validation

2. **Analysis Trigger**:
   - "Analyze" button
   - Loading state
   - API POST request

3. **Results Display**:
   - Risk score badge (color-coded)
   - Indicator list
   - Explanation card
   - Recommended actions

**State Management**:
```jsx
const [emailHeaders, setEmailHeaders] = useState('')
const [emailBody, setEmailBody] = useState('')
const [analysisResult, setAnalysisResult] = useState(null)
const [isLoading, setIsLoading] = useState(false)
const [error, setError] = useState(null)
```

---

#### `frontend/src/index.css`
**Purpose**: Global styles and TailwindCSS imports

**Contents**:
- TailwindCSS base imports
- Custom animations (slideIn, spin)
- Scrollbar styling
- CSS variables
- Font configuration

---

#### `frontend/package.json`
**Purpose**: Node.js project configuration and dependencies

**Key Dependencies**:
- `react@18.2.0` - UI library
- `react-dom@18.2.0` - DOM rendering
- `lucide-react@0.294.0` - Icon library

**Dev Dependencies**:
- `vite@5.0.8` - Build tool
- `tailwindcss@3.4.0` - CSS framework
- `@vitejs/plugin-react@4.2.1` - React plugin

**Scripts**:
- `npm run dev` - Development server
- `npm run build` - Production build
- `npm run preview` - Preview production build

---

#### `frontend/vite.config.js`
**Purpose**: Vite build tool configuration

**Key Settings**:
- Port: 5173
- Proxy: `/api` → `http://localhost:5000`
- React plugin enabled

**Why Vite?**
- Fast HMR (Hot Module Replacement)
- Modern ES modules
- Optimized production builds

---

#### `frontend/tailwind.config.js`
**Purpose**: TailwindCSS customization

**Custom Theme**:
```javascript
colors: {
  primary: {
    50: '#f0f9ff',   // Light blue
    500: '#0ea5e9',  // Medium blue
    700: '#0369a1'   // Dark blue
  }
}
```

---

## 🔄 Data Flow Architecture

### Request Flow
```
User Input (Frontend)
    ↓
    React State Update (emailBody, emailHeaders)
    ↓
    Validate Input (not empty)
    ↓
    POST /api/analyze
    ↓
Flask Route Handler (app.py)
    ↓
    Validate JSON
    ↓
    Call analyze_email() (analysis_engine.py)
    ↓
    Extract URLs, domains, keywords
    ↓
    Run 7 Rule-Based Checks
    ↓
    Call LLM Analysis (mock or real)
    ↓
    Calculate Combined Risk Score
    ↓
    Generate Explanation & Actions
    ↓
    Return JSON Response
    ↓
React Updates State (analysisResult)
    ↓
    Render Results UI
```

### Data Structures

**API Request**:
```json
{
  "headers": "From: ...\nSubject: ...",
  "body": "Email content...",
  "metadata": {  // Optional
    "reported_by": "user@company.com"
  }
}
```

**API Response**:
```json
{
  "risk_score": 85,
  "classification": "likely_phishing",
  "priority": "HIGH",
  "indicators": [
    "URL shortener detected: bit.ly",
    "Suspicious TLD: .tk"
  ],
  "explanation": "Email exhibits multiple...",
  "recommended_action": "BLOCK sender...",
  "llm_confidence": 88,
  "detected_urls": ["http://bit.ly/..."],
  "sender_domain": "paypa1-verify.com",
  "analysis_time_ms": 234
}
```

---

## 🧩 Component Interaction Map

```
┌─────────────────────────────────────────────────────────┐
│                      USER BROWSER                        │
│  ┌────────────────────────────────────────────────┐    │
│  │         React App (App.jsx)                    │    │
│  │  ┌──────────────┐  ┌──────────────┐           │    │
│  │  │ Email Input  │  │ Result View  │           │    │
│  │  │  Component   │  │  Component   │           │    │
│  │  └──────────────┘  └──────────────┘           │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
                       ↓ HTTP POST/GET ↑
┌─────────────────────────────────────────────────────────┐
│                    FLASK BACKEND                         │
│  ┌────────────────────────────────────────────────┐    │
│  │         API Layer (app.py)                     │    │
│  │  • /api/health                                 │    │
│  │  • /api/analyze                                │    │
│  │  • /api/indicators                             │    │
│  └────────────────────────────────────────────────┘    │
│                       ↓                                  │
│  ┌────────────────────────────────────────────────┐    │
│  │    Analysis Engine (analysis_engine.py)        │    │
│  │  ┌──────────────────────────────────────┐     │    │
│  │  │  Rule-Based Detection                │     │    │
│  │  │  • URL checks                        │     │    │
│  │  │  • Domain analysis                   │     │    │
│  │  │  • Keyword scanning                  │     │    │
│  │  └──────────────────────────────────────┘     │    │
│  │  ┌──────────────────────────────────────┐     │    │
│  │  │  LLM Integration (mockable)          │     │    │
│  │  │  • Contextual analysis               │     │    │
│  │  │  • Confidence scoring                │     │    │
│  │  └──────────────────────────────────────┘     │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
                       ↓ (Optional)
┌─────────────────────────────────────────────────────────┐
│              EXTERNAL SERVICES                           │
│  • OpenAI GPT-4 API                                     │
│  • Redis Cache                                          │
│  • PostgreSQL Database                                  │
│  • Threat Intelligence Feeds                            │
└─────────────────────────────────────────────────────────┘
```

---

## 🎯 Module Responsibilities Matrix

| Module | Purpose | Inputs | Outputs | Dependencies |
|--------|---------|--------|---------|--------------|
| `app.py` | API endpoints | HTTP requests | JSON responses | Flask, analysis_engine |
| `analysis_engine.py` | Detection logic | Email dict | Risk analysis dict | re, urllib.parse |
| `App.jsx` | UI & state | User input | Rendered HTML | React, lucide-react |
| `index.css` | Styling | - | CSS classes | TailwindCSS |
| `vite.config.js` | Build config | - | Build settings | Vite |

---

## 🧪 Testing Strategy

### Backend Tests (`backend/tests/`)

**test_analysis.py**:
```python
def test_url_shortener_detection():
    urls = ['http://bit.ly/abc123']
    detected, list = check_url_shorteners(urls)
    assert detected == True
    assert 'bit.ly' in list

def test_full_analysis():
    email = {
        'headers': 'From: phishing@malicious.tk',
        'body': 'Click here immediately: http://bit.ly/phish'
    }
    result = analyze_email(email)
    assert result['risk_score'] > 60
    assert result['classification'] == 'likely_phishing'
```

**test_api.py**:
```python
def test_health_endpoint(client):
    response = client.get('/api/health')
    assert response.status_code == 200

def test_analyze_endpoint(client):
    response = client.post('/api/analyze', json={
        'body': 'Urgent: verify account'
    })
    assert response.status_code == 200
    assert 'risk_score' in response.json
```

### Frontend Tests (Future)

- Component rendering tests (React Testing Library)
- API integration tests (Mock Service Worker)
- E2E tests (Playwright/Cypress)

---

## 📦 Build & Deployment Artifacts

### Development Build
```bash
# Backend: Python modules in-place
python backend/app.py

# Frontend: Vite dev server with HMR
npm run dev  # → http://localhost:5173
```

### Production Build
```bash
# Backend: WSGI server
gunicorn --bind 0.0.0.0:5000 app:app

# Frontend: Static files
npm run build  # → frontend/dist/
# dist/
#   ├── index.html
#   ├── assets/
#   │   ├── index-[hash].js
#   │   └── index-[hash].css
```

---

## 🔒 Security Considerations by Module

### `app.py` Security
- ✅ CORS validation
- ✅ Input validation
- ✅ Error sanitization (no stack traces to client)
- ⚠️ Rate limiting (commented, needs implementation)
- ⚠️ Authentication (not implemented)

### `analysis_engine.py` Security
- ✅ Regex input validation (no code execution)
- ✅ No external command execution
- ⚠️ LLM prompt injection (needs sanitization for real API)
- ✅ No file system access

### `App.jsx` Security
- ✅ React auto-escapes XSS
- ✅ No dangerouslySetInnerHTML used
- ⚠️ API URL should use HTTPS in production
- ✅ No sensitive data in localStorage

---

## 🎓 Interview Discussion Points

**Q: Why separate analysis_engine.py from app.py?**
A: Separation of concerns. API layer (routing, validation) is separate from business logic (detection rules). Makes testing easier and allows reusing analysis engine in other contexts (CLI tool, batch processor).

**Q: Why Vite over Create React App?**
A: Vite provides faster development server (ES modules), optimized production builds, and modern tooling. CRA is deprecated/unmaintained.

**Q: Why not use a database?**
A: For MVP/portfolio, stateless API is simpler. In production, add PostgreSQL for analysis history, user management, and metrics aggregation.

**Q: How would you add authentication?**
A: Implement JWT tokens in backend, add login UI in frontend, protect /api/analyze with @jwt_required decorator, add user table for analyst accounts.

---

## 📚 Code Quality Standards

### Python (Backend)
- **Style**: PEP 8 compliance
- **Docstrings**: Google style docstrings
- **Type hints**: Used in function signatures
- **Linting**: flake8, black

### JavaScript (Frontend)
- **Style**: Airbnb React style guide
- **Comments**: JSDoc for complex functions
- **Linting**: ESLint + Prettier
- **Naming**: camelCase for variables, PascalCase for components

---

This structure balances simplicity (for portfolio review) with production-readiness (clear upgrade paths). All modules are documented for junior-to-mid level understanding.
