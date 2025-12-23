# Render Build Script
#!/bin/bash

# Install backend dependencies
echo "Installing backend dependencies..."
cd backend
pip install -r requirements.txt
cd ..

# Install frontend dependencies
echo "Installing frontend dependencies..."
cd frontend
npm install

# Build frontend for production
echo "Building frontend..."
npm run build
cd ..

# Copy built frontend to serve with Flask
echo "Copying frontend build to backend..."
cp -r frontend/dist backend/static

echo "Build complete!"