#!/bin/bash

# Core_Link Frontend Deployment Script for cPanel
# This script builds and deploys the Next.js frontend to cPanel hosting

echo "🚀 Starting Core_Link Frontend Deployment"

# Configuration
FRONTEND_DIR="frontend"
BUILD_DIR="dist"

# Step 1: Install dependencies
echo "📦 Installing dependencies..."
cd $FRONTEND_DIR
npm ci

# Step 2: Build the application
echo "🔨 Building Next.js application..."
npm run build

# Step 3: Prepare static export (if using static export)
# Uncomment if you want static export instead of Node.js server
# echo "📤 Exporting static files..."
# npm run export

# Step 4: Create deployment archive
echo "📦 Creating deployment archive..."
tar -czf ../frontend-deploy.tar.gz .next/ package.json public/ next.config.js

echo "✅ Build complete!"
echo ""
echo "Next steps:"
echo "1. Upload frontend-deploy.tar.gz to your cPanel public_html or subdomain directory"
echo "2. Extract the archive: tar -xzf frontend-deploy.tar.gz"
echo "3. Install production dependencies: npm ci --production"
echo "4. Start the application with Node.js or configure as static export"
echo ""
echo "For Vercel deployment:"
echo "1. Push code to GitHub"
echo "2. Connect repository to Vercel"
echo "3. Set environment variables in Vercel dashboard"
echo "4. Deploy!"
