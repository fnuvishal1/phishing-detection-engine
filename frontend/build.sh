#!/bin/bash
# Frontend build script for deployment
cd frontend
npm install
npm run build
echo "✅ Frontend build completed successfully"