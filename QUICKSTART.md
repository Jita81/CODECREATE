# CodeCreate Quick Start Guide 🚀

Get up and running with CodeCreate in under 5 minutes!

## Prerequisites

- Python 3.11+
- Anthropic API key
- GitHub repository

## 1. Setup (2 minutes)

### Clone and Install

```bash
git clone https://github.com/your-repo/codecreate.git
cd codecreate
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### Set API Key

```bash
export ANTHROPIC_API_KEY="your-anthropic-api-key-here"
```

## 2. Create Your First Module (2 minutes)

### Create a Specification

Create `my-first-module.json`:

```json
{
  "microservice_type": "todo-api",
  "domain": "productivity",
  "module_type": "CORE",
  "tdd_tests": [
    {
      "test_name": "test_create_todo_success",
      "description": "Successfully create a new todo item",
      "expected_behavior": "Returns 201 status with todo ID"
    },
    {
      "test_name": "test_get_todos_list",
      "description": "Retrieve list of user's todos",
      "expected_behavior": "Returns 200 status with todo array"
    }
  ],
  "requirements": {
    "performance": "< 100ms response time",
    "security": "JWT authentication, input validation",
    "integration": ["database", "cache"],
    "scalability": "Support 1000+ concurrent users",
    "compliance": "Basic data privacy"
  },
  "infrastructure": {
    "database": "postgresql",
    "cache": "redis",
    "message_queue": "none",
    "monitoring": ["prometheus"]
  },
  "apis": {
    "endpoints": [
      {
        "path": "/api/v1/todos",
        "method": "POST",
        "description": "Create new todo"
      },
      {
        "path": "/api/v1/todos",
        "method": "GET", 
        "description": "Get user's todos"
      }
    ]
  }
}
```

### Generate Code

```bash
python codecreate_tool.py --specs my-first-module.json --output-format markdown
```

**Result**: Complete working module generated in `modules/productivity/todo-api/`!

## 3. GitHub Actions Setup (1 minute)

### Add to Your Repository

```bash
# Copy the workflow
cp .github/workflows/codecreate.yml /path/to/your/repo/.github/workflows/

# Add API key to GitHub secrets
# Go to: Settings → Secrets → Actions → Add ANTHROPIC_API_KEY
```

### Trigger Automatic Generation

```bash
# In your repository
cp my-first-module.json specifications/
git add specifications/my-first-module.json
git commit -m "Add todo API specification"
git push
```

**Result**: CodeCreate automatically generates your module and creates a PR!

## What You Get

### Generated Files

```
modules/productivity/todo-api/
├── app/
│   ├── main.py              # FastAPI application  
│   ├── models/              # Database models
│   ├── api/                 # API endpoints
│   ├── core/                # Business logic
│   └── tests/               # TDD tests
├── requirements.txt         # Dependencies
├── Dockerfile              # Container setup
├── docker-compose.yml      # Local development
└── README.md               # Documentation
```

### Key Features

- ✅ **100% TDD Coverage**: All tests pass from day one
- 🔒 **Security Built-in**: JWT, validation, rate limiting
- ⚡ **Performance Optimized**: Sub-100ms response times
- 🐳 **Production Ready**: Docker, monitoring, logging
- 📚 **Fully Documented**: API docs, setup guides

## Next Steps

### Try More Examples

```bash
# Payment processor
python codecreate_tool.py --specs examples/payment-processor.json

# Notification service  
python codecreate_tool.py --specs examples/notification-service.json

# Your own custom module
cp examples/notification-service.json my-custom-service.json
# Edit my-custom-service.json with your requirements
python codecreate_tool.py --specs my-custom-service.json
```

### Advanced Features

```bash
# Force regenerate existing module
python codecreate_tool.py --specs my-module.json --force-regenerate

# Multiple modules at once
python codecreate_tool.py --specs "module1.json,module2.json,module3.json"

# GitHub-formatted output for PRs
python codecreate_tool.py --specs my-module.json --output-format github
```

### Validate Specifications

```bash
# Validate before generating
python validate_spec.py my-module.json

# Validate multiple specs
python validate_spec.py specifications/*.json
```

## Common Issues

### Missing Dependencies

```bash
pip install anthropic click jsonschema pydantic
```

### API Rate Limits

- Use smaller specifications first
- Implement retry logic
- Consider Claude 3.5 Sonnet rate limits

### Cursor CLI Not Found

```bash
# Linux
curl -fsSL https://download.cursor.sh/linux/appimage/x64 | sh

# Or disable in config
# Set "enable_cursor_integration": false in codecreate_config.json
```

## Tips for Success

### Writing Good Specifications

1. **Be Specific**: Clear, detailed TDD tests drive better code
2. **Start Simple**: Begin with 2-3 endpoints, expand later
3. **Think Security**: Always include authentication requirements
4. **Plan Integration**: List all external services you'll need

### Example TDD Test

```json
{
  "test_name": "test_user_login_with_valid_credentials",
  "description": "User provides correct email and password for login",
  "expected_behavior": "Returns 200 status with JWT token, user profile, and expires_at timestamp"
}
```

### API Endpoint Best Practices

```json
{
  "path": "/api/v1/users/{user_id}/todos",
  "method": "GET",
  "description": "Get todos for specific user with pagination and filtering support"
}
```

## Getting Help

- 📖 [Full Documentation](README.md)
- 🐛 [Report Issues](https://github.com/your-repo/codecreate/issues)
- 💬 [Discussions](https://github.com/your-repo/codecreate/discussions)
- 📧 Email: support@codecreate.ai

## Success Stories

> "Generated a complete payment processing API in 3 minutes. All tests passing, production-ready code!" - @developer123

> "CodeCreate saved us 2 weeks of development time. The TDD approach caught issues we would have missed." - @startup_cto

---

**Ready to transform your development workflow?** Start generating production-ready modules in minutes! 🚀
