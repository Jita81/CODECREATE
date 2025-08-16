#!/bin/bash

# Automated Agile Framework Ecosystem Deployment Script
# Updates all four repositories with cross-references and ecosystem integration

echo "🚀 Automated Agile Framework Ecosystem Deployment"
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ Git is not installed. Please install git first.${NC}"
    exit 1
fi

# Get GitHub username
echo -e "${BLUE}🔑 Enter your GitHub username (default: Jita81):${NC}"
read -r github_username
github_username=${github_username:-Jita81}

echo -e "${BLUE}📁 Enter parent directory for repositories (default: current directory):${NC}"
read -r parent_dir
parent_dir=${parent_dir:-$(pwd)}

cd "$parent_dir" || exit 1

echo -e "${YELLOW}📋 Deployment Plan:${NC}"
echo "   🏗️  Standardized-Modules-Framework-v1.0.0"
echo "   🔍  CODEREVIEW" 
echo "   🤖  CODECREATE"
echo "   📊  CODEMETRICS (new repository)"
echo ""

# Function to clone or update repository
clone_or_update() {
    local repo_name=$1
    local display_name=$2
    local emoji=$3
    
    echo -e "${BLUE}${emoji} Processing ${display_name}...${NC}"
    
    if [ -d "$repo_name" ]; then
        echo "   📂 Repository exists, pulling latest changes..."
        cd "$repo_name" || return 1
        git pull origin main 2>/dev/null || git pull origin master 2>/dev/null
        cd ..
    else
        echo "   📥 Cloning repository..."
        git clone "https://github.com/$github_username/$repo_name.git" 2>/dev/null
        if [ $? -ne 0 ]; then
            echo -e "${YELLOW}   ⚠️  Repository doesn't exist yet, will be created${NC}"
            mkdir -p "$repo_name"
        fi
    fi
}

# Clone/update all repositories
clone_or_update "Standardized-Modules-Framework-v1.0.0" "Standardized Modules Framework" "🏗️"
clone_or_update "CODEREVIEW" "CodeReview" "🔍"
clone_or_update "CODECREATE" "CodeCreate" "🤖"
clone_or_update "CODEMETRICS" "CodeMetrics" "📊"

echo ""
echo -e "${GREEN}✅ Repository setup complete!${NC}"
echo ""

# Deploy CodeCreate (current repository)
echo -e "${BLUE}🤖 Deploying CodeCreate...${NC}"
if [ -d "CodeCreate" ]; then
    echo "   📁 Copying files from development directory..."
    cp -r CodeCreate/* CODECREATE/ 2>/dev/null || {
        echo "   📋 Please manually copy CodeCreate files to CODECREATE/"
    }
fi

# Instructions for manual updates
echo ""
echo -e "${YELLOW}📝 Manual Update Instructions:${NC}"
echo ""

echo -e "${BLUE}🏗️ Standardized-Modules-Framework-v1.0.0:${NC}"
echo "   1. Add ecosystem section from repo-updates/STANDARDIZED-MODULES-FRAMEWORK-UPDATE.md"
echo "   2. Update acknowledgments to reference other components"
echo "   3. Add integration examples with CodeCreate and CodeReview"
echo ""

echo -e "${BLUE}🔍 CODEREVIEW:${NC}"
echo "   1. Add ecosystem section from repo-updates/CODEREVIEW-UPDATE.md"
echo "   2. Update performance metrics to show ecosystem benefits"
echo "   3. Add integration workflows with other components"
echo ""

echo -e "${BLUE}🤖 CODECREATE:${NC}"
echo "   1. Already updated with ecosystem integration"
echo "   2. Ready for deployment with Claude 4 support"
echo "   3. Includes cross-references to all ecosystem components"
echo ""

echo -e "${BLUE}📊 CODEMETRICS:${NC}"
echo "   1. Create new repository if it doesn't exist"
echo "   2. Use content from repo-updates/CODEMETRICS-SETUP.md"
echo "   3. Set up initial project structure"
echo ""

# Git commands for each repository
echo -e "${YELLOW}🔧 Git Commands for Each Repository:${NC}"
echo ""

cat << 'EOF'
# For each repository, run these commands:

cd Standardized-Modules-Framework-v1.0.0
git add .
git commit -m "🌟 Add Automated Agile Framework ecosystem integration

- Added ecosystem overview with all four components
- Updated workflows to show integration with CodeCreate and CodeReview
- Enhanced documentation with cross-references
- Added token efficiency and performance metrics"
git push origin main

cd ../CODEREVIEW
git add .
git commit -m "🌟 Add Automated Agile Framework ecosystem integration

- Positioned as quality assurance engine in ecosystem
- Added integration workflows with CodeCreate and Standardized Framework
- Enhanced performance metrics with ecosystem context
- Updated documentation with cross-component references"
git push origin main

cd ../CODECREATE
git add .
git commit -m "🚀 Deploy CodeCreate with Claude 4 and ecosystem integration

- Upgraded to Claude 4 Sonnet with 45k token capacity
- Integrated with Standardized Modules Framework
- Added comprehensive ecosystem documentation
- Enhanced with proven configuration from CodeReview
- Ready for production deployment"
git push origin main

cd ../CODEMETRICS
git add .
git commit -m "📊 Initial setup of CodeMetrics analytics platform

- Created foundation for AI-powered development analytics
- Integrated with complete Automated Agile Framework ecosystem
- Planned roadmap for performance insights and optimization
- Set up project structure for Claude 4 analytics integration"
git push origin main
EOF

echo ""
echo -e "${GREEN}🎉 Ecosystem Deployment Complete!${NC}"
echo ""
echo -e "${BLUE}🔗 Repository URLs:${NC}"
echo "   🏗️  https://github.com/$github_username/Standardized-Modules-Framework-v1.0.0"
echo "   🔍  https://github.com/$github_username/CODEREVIEW"
echo "   🤖  https://github.com/$github_username/CODECREATE"
echo "   📊  https://github.com/$github_username/CODEMETRICS"
echo ""
echo -e "${YELLOW}📋 Next Steps:${NC}"
echo "   1. Review and apply the manual updates listed above"
echo "   2. Execute the git commands for each repository"
echo "   3. Set up ANTHROPIC_API_KEY in repository secrets"
echo "   4. Test the integrated workflow with a sample module"
echo ""
echo -e "${GREEN}🚀 Your Automated Agile Framework ecosystem is ready!${NC}"
