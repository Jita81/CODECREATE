"""
Test configuration and fixtures for CodeCreate tests
"""

import json
import pytest
from pathlib import Path
from unittest.mock import Mock, MagicMock
from typing import Dict, Any

from codecreate_tool import ModuleSpec, TDDTest, ModuleRequirements, Infrastructure, APIEndpoint


@pytest.fixture
def sample_tdd_tests():
    """Sample TDD tests for testing"""
    return [
        TDDTest(
            test_name="test_user_registration_success",
            description="Successfully register a new user with valid credentials",
            expected_behavior="Returns 201 status with user ID and confirmation token"
        ),
        TDDTest(
            test_name="test_user_login_valid_credentials",
            description="User login with correct username and password",
            expected_behavior="Returns JWT token and user profile data"
        )
    ]


@pytest.fixture
def sample_requirements():
    """Sample module requirements for testing"""
    return ModuleRequirements(
        performance="< 200ms response time for login/register",
        security="Password hashing with bcrypt, JWT with RS256, rate limiting",
        integration=["database", "email-service", "logging-service"],
        scalability="Support 1000+ concurrent users",
        compliance="GDPR compliant user data handling"
    )


@pytest.fixture
def sample_infrastructure():
    """Sample infrastructure configuration for testing"""
    return Infrastructure(
        database="postgresql",
        cache="redis",
        message_queue="rabbitmq",
        monitoring=["prometheus", "grafana"]
    )


@pytest.fixture
def sample_api_endpoints():
    """Sample API endpoints for testing"""
    return [
        APIEndpoint(
            path="/api/v1/auth/register",
            method="POST",
            description="User registration endpoint"
        ),
        APIEndpoint(
            path="/api/v1/auth/login",
            method="POST",
            description="User login endpoint"
        )
    ]


@pytest.fixture
def sample_module_spec(sample_tdd_tests, sample_requirements, sample_infrastructure, sample_api_endpoints):
    """Complete sample module specification for testing"""
    return ModuleSpec(
        microservice_type="user-authentication-api",
        domain="identity-management",
        module_type="CORE",
        tdd_tests=sample_tdd_tests,
        requirements=sample_requirements,
        infrastructure=sample_infrastructure,
        apis={"endpoints": sample_api_endpoints}
    )


@pytest.fixture
def sample_spec_json():
    """Sample specification as JSON data"""
    return {
        "microservice_type": "user-authentication-api",
        "domain": "identity-management",
        "module_type": "CORE",
        "tdd_tests": [
            {
                "test_name": "test_user_registration_success",
                "description": "Successfully register a new user with valid credentials",
                "expected_behavior": "Returns 201 status with user ID and confirmation token"
            },
            {
                "test_name": "test_user_login_valid_credentials",
                "description": "User login with correct username and password",
                "expected_behavior": "Returns JWT token and user profile data"
            }
        ],
        "requirements": {
            "performance": "< 200ms response time for login/register",
            "security": "Password hashing with bcrypt, JWT with RS256, rate limiting",
            "integration": ["database", "email-service", "logging-service"],
            "scalability": "Support 1000+ concurrent users",
            "compliance": "GDPR compliant user data handling"
        },
        "infrastructure": {
            "database": "postgresql",
            "cache": "redis",
            "message_queue": "rabbitmq",
            "monitoring": ["prometheus", "grafana"]
        },
        "apis": {
            "endpoints": [
                {
                    "path": "/api/v1/auth/register",
                    "method": "POST",
                    "description": "User registration endpoint"
                },
                {
                    "path": "/api/v1/auth/login",
                    "method": "POST",
                    "description": "User login endpoint"
                }
            ]
        }
    }


@pytest.fixture
def mock_anthropic_client():
    """Mock Anthropic client for testing"""
    mock_client = Mock()
    mock_response = Mock()
    mock_content = Mock()
    mock_content.text = '{"MISSING_IMPLEMENTATIONS": ["test implementation"], "TDD_GAPS": ["test_user_registration"], "ARCHITECTURE_RECOMMENDATIONS": ["clean architecture"], "PRIORITY_ORDER": ["tests", "api"], "INTEGRATION_POINTS": ["database"]}'
    mock_response.content = [mock_content]
    mock_client.messages.create.return_value = mock_response
    return mock_client


@pytest.fixture
def temp_spec_file(tmp_path, sample_spec_json):
    """Create a temporary specification file for testing"""
    spec_file = tmp_path / "test_spec.json"
    spec_file.write_text(json.dumps(sample_spec_json, indent=2))
    return spec_file


@pytest.fixture
def temp_output_dir(tmp_path):
    """Create a temporary output directory for testing"""
    output_dir = tmp_path / "modules" / "test-domain" / "test-service"
    output_dir.mkdir(parents=True)
    return output_dir


@pytest.fixture
def mock_cursor_available():
    """Mock Cursor CLI availability"""
    return True


@pytest.fixture
def mock_cursor_unavailable():
    """Mock Cursor CLI unavailability"""
    return False


@pytest.fixture
def sample_generated_content():
    """Sample generated code content for testing"""
    return '''
FILE: app/main.py
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

FILE: app/models/user.py
```python
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
```

FILE: requirements.txt
```
fastapi==0.104.1
sqlalchemy==2.0.23
```
'''


@pytest.fixture
def sample_analysis_result():
    """Sample analysis result for testing"""
    return {
        "MISSING_IMPLEMENTATIONS": [
            "User authentication endpoints",
            "JWT token handling",
            "Password hashing utilities"
        ],
        "TDD_GAPS": [
            "test_user_registration_success",
            "test_user_login_valid_credentials"
        ],
        "ARCHITECTURE_RECOMMENDATIONS": [
            "Implement clean architecture with separation of concerns",
            "Use dependency injection for database connections",
            "Implement proper error handling middleware"
        ],
        "PRIORITY_ORDER": [
            "Database models and connections",
            "Authentication business logic",
            "API endpoints",
            "Security middleware",
            "Monitoring and logging"
        ],
        "INTEGRATION_POINTS": [
            "database",
            "email-service", 
            "logging-service"
        ]
    }
