# 🚀 Deploy Your Phishing Detection App - COMPLETE GUIDE

## **Option 1: Render (EASIEST - Recommended) 🎯**

### **Why Render?**
- ✅ **FREE** hosting for both frontend & backend
- ✅ **Automatic HTTPS** and custom domains
- ✅ **Zero-config** deployment from GitHub
- ✅ **Always online** - no sleep mode
- ✅ **Professional URLs** like `your-app.onrender.com`

### **Step-by-Step Deployment:**

#### **1. Push to GitHub First** 📤
```bash
# Navigate to your project
cd Desktop/phishing-triage-app

# Initialize git (if not done)
git init
git add .
git commit -m "Initial commit - Phishing Detection Engine"

# Create repo on GitHub.com:
# Go to: https://github.com/new
# Repository name: phishing-detection-engine
# Choose: Public
# DON'T add README, .gitignore, license
# Click "Create repository"

# Connect and push
git remote add origin https://github.com/YOUR_USERNAME/phishing-detection-engine.git
git branch -M main
git push -u origin main
```

#### **2. Deploy Backend API** 🔧
1. **Go to:** https://render.com
2. **Sign up** with GitHub
3. **Click "New" → "Web Service"**
4. **Connect your `phishing-detection-engine` repo**
5. **Configure:**
   - **Name:** `phishing-api` 
   - **Root Directory:** `backend`
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python app.py`
   - **Instance Type:** `Free`
6. **Click "Deploy"**
7. **Copy your API URL:** `https://phishing-api.onrender.com`

#### **3. Deploy Frontend App** 🎨
1. **Click "New" → "Static Site"**
2. **Connect same repo**
3. **Configure:**
   - **Name:** `phishing-detector`
   - **Root Directory:** `frontend`
   - **Build Command:** `npm install && npm run build`
   - **Publish Directory:** `dist`
   - **Environment Variables:**
     - Key: `VITE_API_URL`
     - Value: `https://phishing-api.onrender.com` (your backend URL)
4. **Click "Deploy"**

### **🎉 LIVE URLS:**
- **Main App:** `https://phishing-detector.onrender.com`
- **API:** `https://phishing-api.onrender.com/api/health`

---

## **Option 2: Vercel (Alternative) ⚡**

### **Deploy Backend:**
1. Go to **vercel.com** → Sign up with GitHub
2. **Import project** → Select your repo
3. **Root Directory:** `backend`
4. **Framework:** Other
5. **Deploy**

### **Deploy Frontend:**
1. **New Project** → Same repo
2. **Root Directory:** `frontend`  
3. **Framework:** Vite
4. **Environment Variables:**
   - `VITE_API_URL`: Your backend Vercel URL
5. **Deploy**

---

## **Option 3: Netlify (Frontend) + Railway (Backend) 🚂**

### **Netlify (Frontend):**
1. **netlify.com** → Drag & drop your `frontend/dist` folder
2. Or connect GitHub repo

### **Railway (Backend):**
1. **railway.app** → Deploy from GitHub
2. **Root Directory:** `backend`
3. **Python template**

---

## **📋 Resume-Ready URLs:**

Once deployed, add these to your **resume** and **LinkedIn:**

**Live Demo:** https://phishing-detector.onrender.com  
**Source Code:** https://github.com/YOUR_USERNAME/phishing-detection-engine  
**API Documentation:** https://phishing-api.onrender.com/api/health

---

## **🐛 Common Issues & Fixes:**

### **Build Failures:**
- **Python issues:** Add `python-3.11.0` to `backend/runtime.txt`
- **Node issues:** Add `"engines": {"node": "18.x"}` to `frontend/package.json`
- **Missing deps:** Check `requirements.txt` and `package.json`

### **CORS Errors:**
```python
# In backend/app.py, ensure this line exists:
CORS(app, origins=["*"])
```

### **API Not Connecting:**
- Check environment variable `VITE_API_URL` in frontend
- Verify backend URL is correct
- Test API health: `/api/health`

---

## **🚀 What You Get:**

✅ **Professional live demo** for interviews  
✅ **Public GitHub repository** with clean code  
✅ **Resume-worthy project URLs**  
✅ **Always-online** application  
✅ **Free hosting** (no credit card required)  

---

## **🎯 Next Steps:**

1. **Test your live app** - Try all features
2. **Update your resume** with the live URL
3. **Add to LinkedIn projects** section
4. **Screenshot** the app for your portfolio
5. **Practice demo** for interviews

**Your app will be accessible worldwide at:** `https://phishing-detector.onrender.com`

**Perfect for job applications!** 🎉