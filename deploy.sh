#!/bin/bash
# Deploy script for Render

echo "🚀 Deploying Stock Dashboard to Render..."
echo ""

# Check if render CLI is installed
if ! command -v render &> /dev/null; then
    echo "Installing Render CLI..."
    curl -fsSL https://raw.githubusercontent.com/render-oss/render-cli/main/install.sh | bash
fi

echo ""
echo "📦 Preparing deployment..."
echo ""

# Instructions
echo "To deploy manually:"
echo "1. Go to https://dashboard.render.com"
echo "2. Click 'New +' → 'Web Service'"
echo "3. Connect your GitHub repo"
echo "4. Set environment variable:"
echo "   ALPHA_VANTAGE_API_KEY=814LQUF70RB7Y9DT"
echo "5. Deploy!"
echo ""
echo "Or use the render.yaml blueprint file in this directory."
