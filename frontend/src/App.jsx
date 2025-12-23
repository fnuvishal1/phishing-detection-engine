/**
 * Phishing Email Triage System - Main React Application
 * 
 * Professional-grade email analysis interface for security operations
 * Built by Vishal
 */

import React, { useState } from 'react';
import { Shield, AlertTriangle, CheckCircle, Mail, Loader2, Info, Clock, Activity } from 'lucide-react';

// Backend API configuration
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

function App() {
  // =========================================================================
  // STATE MANAGEMENT
  // =========================================================================
  
  const [emailHeaders, setEmailHeaders] = useState('');
  const [emailBody, setEmailBody] = useState('');
  const [analysisResult, setAnalysisResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // =========================================================================
  // EXAMPLE EMAIL TEMPLATES (For Testing)
  // =========================================================================
  
  const exampleEmails = {
    benign: {
      headers: `From: notifications@linkedin.com
To: john.doe@company.com
Subject: You appeared in 5 searches this week
Date: Mon, 22 Dec 2024 10:30:00 -0800`,
      body: `Hi John,

Your profile was viewed by recruiters at Microsoft, Google, and 3 other companies this week.

Keep your profile updated to attract more opportunities.

Best regards,
The LinkedIn Team

Unsubscribe: https://www.linkedin.com/e/settings`
    },
    
    phishing: {
      headers: `From: security@paypa1-verify.com
To: victim@company.com
Subject: URGENT: Verify your account immediately
Date: Mon, 22 Dec 2024 11:45:00 -0800`,
      body: `Dear Valued Customer,

Your PayPal account has been temporarily suspended due to unusual activity detected.

You must verify your identity immediately to avoid permanent account closure.

Click here to verify now: http://bit.ly/pp-verify-urgent

This verification link expires in 24 hours. Act now!

Regards,
PayPal Security Team`
    },
    
    suspicious: {
      headers: `From: billing@amaz0n-services.xyz
To: customer@company.com
Subject: Invoice #47281 - Payment Required
Date: Mon, 22 Dec 2024 09:15:00 -0800`,
      body: `Hello,

Your recent order has been processed. Please review the attached invoice and confirm your payment details have not changed.

Order Total: $847.99

Update payment method: https://aws-billing.xyz/invoice/47281

If you did not make this purchase, contact us immediately.

Amazon Web Services`
    }
  };

  // =========================================================================
  // API INTERACTION
  // =========================================================================
  
  const handleAnalyze = async () => {
    // Input validation
    if (!emailBody.trim()) {
      setError('Please enter email content to analyze');
      return;
    }

    setIsLoading(true);
    setError(null);
    setAnalysisResult(null);

    try {
      const response = await fetch(`${API_URL}/api/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          headers: emailHeaders,
          body: emailBody
        })
      });

      if (!response.ok) {
        throw new Error(`Analysis failed: ${response.statusText}`);
      }

      const data = await response.json();
      setAnalysisResult(data);
    } catch (err) {
      setError(`Failed to analyze email: ${err.message}`);
      console.error('Analysis error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  // =========================================================================
  // UTILITY FUNCTIONS
  // =========================================================================
  
  const loadExample = (type) => {
    const example = exampleEmails[type];
    setEmailHeaders(example.headers);
    setEmailBody(example.body);
    setAnalysisResult(null);
    setError(null);
  };

  const clearForm = () => {
    setEmailHeaders('');
    setEmailBody('');
    setAnalysisResult(null);
    setError(null);
  };

  // Risk score to color mapping
  const getRiskColor = (score) => {
    if (score <= 30) return 'text-emerald-600 bg-emerald-50 border-emerald-200';
    if (score <= 60) return 'text-amber-600 bg-amber-50 border-amber-200';
    return 'text-rose-600 bg-rose-50 border-rose-200';
  };

  const getRiskBadgeColor = (score) => {
    if (score <= 30) return 'bg-emerald-500';
    if (score <= 60) return 'bg-amber-500';
    return 'bg-rose-500';
  };

  const getRiskIcon = (score) => {
    if (score <= 30) return <CheckCircle className="w-6 h-6" />;
    if (score <= 60) return <Info className="w-6 h-6" />;
    return <AlertTriangle className="w-6 h-6" />;
  };

  // =========================================================================
  // RENDER UI
  // =========================================================================
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Header Bar */}
      <div className="bg-slate-950/50 border-b border-slate-700/50 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-blue-500/10 rounded-lg">
                <Shield className="w-7 h-7 text-blue-400" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">
                  Phishing Detection Engine
                </h1>
                <p className="text-sm text-slate-400">Advanced Email Security Analysis</p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2 text-emerald-400">
                <Activity className="w-4 h-4" />
                <span className="text-sm font-medium">System Online</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Main Content Grid */}
        <div className="grid lg:grid-cols-2 gap-6">
          {/* Left Panel - Input Section */}
          <div className="space-y-6">
            {/* Input Card */}
            <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl border border-slate-700/50 overflow-hidden">
              <div className="bg-slate-900/50 px-6 py-4 border-b border-slate-700/50">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Mail className="w-5 h-5 text-blue-400" />
                    <h2 className="text-lg font-semibold text-white">Email Analysis</h2>
                  </div>
                  
                  {/* Quick Load Examples */}
                  <div className="flex gap-2">
                    <button
                      onClick={() => loadExample('benign')}
                      className="px-3 py-1.5 text-xs bg-emerald-500/10 text-emerald-400 rounded-lg hover:bg-emerald-500/20 transition border border-emerald-500/20"
                      title="Load safe email example"
                    >
                      Safe
                    </button>
                    <button
                      onClick={() => loadExample('suspicious')}
                      className="px-3 py-1.5 text-xs bg-amber-500/10 text-amber-400 rounded-lg hover:bg-amber-500/20 transition border border-amber-500/20"
                      title="Load suspicious email example"
                    >
                      Suspicious
                    </button>
                    <button
                      onClick={() => loadExample('phishing')}
                      className="px-3 py-1.5 text-xs bg-rose-500/10 text-rose-400 rounded-lg hover:bg-rose-500/20 transition border border-rose-500/20"
                      title="Load phishing email example"
                    >
                      Threat
                    </button>
                  </div>
                </div>
              </div>

              <div className="p-6 space-y-4">
                {/* Email Headers Input */}
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Email Headers
                  </label>
                  <textarea
                    value={emailHeaders}
                    onChange={(e) => setEmailHeaders(e.target.value)}
                    placeholder="From: sender@domain.com&#10;To: recipient@company.com&#10;Subject: Email subject&#10;Date: Mon, 22 Dec 2024 10:00:00"
                    className="w-full h-28 p-3 bg-slate-900/50 border border-slate-600/50 rounded-lg focus:border-blue-500/50 focus:ring-2 focus:ring-blue-500/20 transition font-mono text-sm text-slate-200 placeholder-slate-500"
                  />
                </div>

                {/* Email Body Input */}
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Email Body <span className="text-rose-400">*</span>
                  </label>
                  <textarea
                    value={emailBody}
                    onChange={(e) => setEmailBody(e.target.value)}
                    placeholder="Paste the email content here for security analysis..."
                    className="w-full h-56 p-3 bg-slate-900/50 border border-slate-600/50 rounded-lg focus:border-blue-500/50 focus:ring-2 focus:ring-blue-500/20 transition font-mono text-sm text-slate-200 placeholder-slate-500"
                  />
                </div>

                {/* Action Buttons */}
                <div className="flex gap-3 pt-2">
                  <button
                    onClick={handleAnalyze}
                    disabled={isLoading}
                    className="flex-1 bg-gradient-to-r from-blue-600 to-blue-500 text-white py-3 px-6 rounded-lg font-semibold hover:from-blue-500 hover:to-blue-400 disabled:from-slate-600 disabled:to-slate-600 disabled:cursor-not-allowed transition shadow-lg shadow-blue-500/20 flex items-center justify-center"
                  >
                    {isLoading ? (
                      <>
                        <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                        Analyzing...
                      </>
                    ) : (
                      <>
                        <Shield className="w-5 h-5 mr-2" />
                        Analyze Email
                      </>
                    )}
                  </button>
                  
                  <button
                    onClick={clearForm}
                    className="px-6 py-3 bg-slate-700/50 text-slate-300 rounded-lg font-semibold hover:bg-slate-700 transition border border-slate-600/50"
                  >
                    Clear
                  </button>
                </div>

                {/* Error Display */}
                {error && (
                  <div className="p-4 bg-rose-500/10 border border-rose-500/20 rounded-lg text-rose-400 animate-slide-in">
                    <p className="font-semibold flex items-center">
                      <AlertTriangle className="w-4 h-4 mr-2" />
                      Error
                    </p>
                    <p className="text-sm mt-1">{error}</p>
                  </div>
                )}
              </div>
            </div>

            {/* Info Panel */}
            <div className="bg-slate-800/30 backdrop-blur-sm rounded-xl border border-slate-700/30 p-5">
              <h3 className="text-sm font-semibold text-slate-300 mb-3">Detection Capabilities</h3>
              <div className="space-y-2 text-xs text-slate-400">
                <div className="flex items-center space-x-2">
                  <div className="w-1.5 h-1.5 bg-blue-400 rounded-full"></div>
                  <span>URL shortener detection (bit.ly, tinyurl)</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-1.5 h-1.5 bg-blue-400 rounded-full"></div>
                  <span>Suspicious domain analysis (.tk, .xyz, .ml)</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-1.5 h-1.5 bg-blue-400 rounded-full"></div>
                  <span>Social engineering pattern recognition</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-1.5 h-1.5 bg-blue-400 rounded-full"></div>
                  <span>AI-powered contextual threat assessment</span>
                </div>
              </div>
            </div>
          </div>

          {/* Right Panel - Results Section */}
          <div className="space-y-6">
            {!analysisResult && !isLoading && (
              <div className="bg-slate-800/30 backdrop-blur-sm rounded-xl border border-slate-700/30 p-12 text-center h-full flex flex-col items-center justify-center">
                <div className="w-20 h-20 bg-slate-700/30 rounded-full flex items-center justify-center mb-4">
                  <Shield className="w-10 h-10 text-slate-500" />
                </div>
                <h3 className="text-lg font-semibold text-slate-300 mb-2">Ready for Analysis</h3>
                <p className="text-sm text-slate-500 max-w-sm">
                  Enter or load an email sample to begin security threat detection and risk assessment
                </p>
              </div>
            )}

            {isLoading && (
              <div className="bg-slate-800/30 backdrop-blur-sm rounded-xl border border-slate-700/30 p-12 text-center h-full flex flex-col items-center justify-center">
                <Loader2 className="w-12 h-12 text-blue-400 animate-spin mb-4" />
                <h3 className="text-lg font-semibold text-slate-300 mb-2">Analyzing Email</h3>
                <p className="text-sm text-slate-500">Running security threat detection algorithms...</p>
              </div>
            )}

            {analysisResult && (
              <div className="space-y-6 animate-slide-in">
                {/* Risk Score Header */}
                <div className={`rounded-xl p-6 border-2 ${getRiskColor(analysisResult.risk_score)} shadow-lg`}>
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      {getRiskIcon(analysisResult.risk_score)}
                      <div>
                        <div className="text-sm font-medium opacity-75 uppercase tracking-wide">
                          Threat Level
                        </div>
                        <div className="text-3xl font-bold mt-1">
                          {analysisResult.risk_score}/100
                        </div>
                      </div>
                    </div>
                    <div className="text-right">
                      <div className={`inline-flex items-center px-4 py-2 rounded-lg font-bold text-sm ${getRiskBadgeColor(analysisResult.risk_score)} text-white shadow-lg`}>
                        {analysisResult.priority}
                      </div>
                      <div className="text-xs mt-2 opacity-75 uppercase tracking-wide font-semibold">
                        {analysisResult.classification.replace('_', ' ')}
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-between pt-4 border-t border-current/20">
                    <div className="flex items-center space-x-2 text-sm opacity-75">
                      <Clock className="w-4 h-4" />
                      <span>Analysis time: {analysisResult.analysis_time_ms}ms</span>
                    </div>
                    <div className="text-sm opacity-75">
                      AI Confidence: {analysisResult.llm_confidence}%
                    </div>
                  </div>
                </div>

                {/* Threat Indicators */}
                <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl border border-slate-700/50 overflow-hidden">
                  <div className="bg-slate-900/50 px-6 py-4 border-b border-slate-700/50">
                    <h3 className="text-lg font-semibold text-white flex items-center">
                      <AlertTriangle className="w-5 h-5 mr-2 text-amber-400" />
                      Detected Indicators
                    </h3>
                  </div>
                  <div className="p-6">
                    <ul className="space-y-3">
                      {analysisResult.indicators.map((indicator, idx) => (
                        <li key={idx} className="flex items-start space-x-3 text-slate-300">
                          <div className="w-2 h-2 bg-amber-400 rounded-full mt-1.5 flex-shrink-0"></div>
                          <span className="text-sm leading-relaxed">{indicator}</span>
                        </li>
                      ))}
                    </ul>

                    {/* Technical Details */}
                    {analysisResult.sender_domain && (
                      <div className="mt-6 pt-6 border-t border-slate-700/50">
                        <h4 className="text-sm font-semibold text-slate-400 mb-3">Technical Details</h4>
                        <div className="space-y-2 text-xs text-slate-500 font-mono">
                          <div className="flex justify-between">
                            <span>Sender Domain:</span>
                            <span className="text-slate-400">{analysisResult.sender_domain}</span>
                          </div>
                          <div className="flex justify-between">
                            <span>URLs Detected:</span>
                            <span className="text-slate-400">{analysisResult.detected_urls.length}</span>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Analysis Explanation */}
                <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl border border-slate-700/50 overflow-hidden">
                  <div className="bg-slate-900/50 px-6 py-4 border-b border-slate-700/50">
                    <h3 className="text-lg font-semibold text-white flex items-center">
                      <Info className="w-5 h-5 mr-2 text-blue-400" />
                      Analysis Summary
                    </h3>
                  </div>
                  <div className="p-6">
                    <p className="text-slate-300 text-sm leading-relaxed">
                      {analysisResult.explanation}
                    </p>
                  </div>
                </div>

                {/* Recommended Actions */}
                <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl border border-slate-700/50 overflow-hidden">
                  <div className="bg-slate-900/50 px-6 py-4 border-b border-slate-700/50">
                    <h3 className="text-lg font-semibold text-white flex items-center">
                      <CheckCircle className="w-5 h-5 mr-2 text-emerald-400" />
                      Recommended Action
                    </h3>
                  </div>
                  <div className="p-6">
                    <p className="text-slate-300 text-sm leading-relaxed font-medium">
                      {analysisResult.recommended_action}
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <footer className="mt-12 text-center">
          <div className="inline-flex items-center space-x-2 text-slate-500 text-sm">
            <Shield className="w-4 h-4" />
            <span>Phishing Detection Engine</span>
            <span>•</span>
            <span>Built by Vishal</span>
          </div>
        </footer>
      </div>
    </div>
  );
}

export default App;
