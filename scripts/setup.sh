#!/bin/bash

# CodeCreate Setup Script
# Prepares the environment for running CodeCreate

set -e

echo "🚀 Setting up CodeCreate environment..."

# Check Python version
python_version=$(python3 --version | cut -d' ' -f2)
required_version="3.11.0"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.11+ required. Current version: $python_version"
    exit 1
fi

echo "✅ Python version: $python_version"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Check for Cursor CLI
if command -v cursor &> /dev/null; then
    echo "✅ Cursor CLI found: $(cursor --version)"
else
    echo "⚠️  Cursor CLI not found. Installing..."
    
    # Detect OS and install Cursor CLI
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        curl -fsSL https://download.cursor.sh/linux/appimage/x64 | sh
        chmod +x cursor
        sudo mv cursor /usr/local/bin/cursor
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "Please install Cursor CLI manually for macOS"
        echo "Visit: https://cursor.sh"
    else
        echo "Unsupported OS for automatic Cursor CLI installation"
    fi
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p modules logs specifications examples

# Copy example specifications
echo "📋 Setting up example specifications..."
if [ ! -f "specifications/user-auth.json" ]; then
    cp jsonexample.json specifications/user-auth.json
fi

if [ ! -f "specifications/payment-processor.json" ]; then
    cp examples/payment-processor.json specifications/
fi

if [ ! -f "specifications/notification-service.json" ]; then
    cp examples/notification-service.json specifications/
fi

# Validate example specifications
echo "🔍 Validating example specifications..."
python validate_spec.py specifications/*.json

# Check environment variables
echo "🔑 Checking environment variables..."
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "⚠️  ANTHROPIC_API_KEY not set. Please export your Anthropic API key:"
    echo "   export ANTHROPIC_API_KEY='your-api-key-here'"
else
    echo "✅ ANTHROPIC_API_KEY is set"
fi

# Create .env.example if it doesn't exist
if [ ! -f ".env.example" ]; then
    cat > .env.example << EOF
# CodeCreate Environment Variables
ANTHROPIC_API_KEY=your-anthropic-api-key-here
CODECREATE_CONFIG=codecreate_config.json
CODECREATE_DEBUG=false
FORCE_REGENERATE=false

# Optional: Cursor CLI integration
ENABLE_CURSOR_INTEGRATION=true

# Optional: GitHub integration
GITHUB_TOKEN=your-github-token-here
EOF
    echo "📝 Created .env.example file"
fi

echo ""
echo "🎉 CodeCreate setup complete!"
echo ""
echo "Next steps:"
echo "1. Set your Anthropic API key: export ANTHROPIC_API_KEY='your-key'"
echo "2. Test with an example: python codecreate_tool.py --specs specifications/user-auth.json"
echo "3. Create your own module specification in the specifications/ directory"
echo ""
echo "For GitHub Actions integration:"
echo "1. Add ANTHROPIC_API_KEY to your repository secrets"
echo "2. Copy .github/workflows/codecreate.yml to your repository"
echo "3. Commit a JSON specification file to trigger the workflow"
echo ""
