"""
Tests for the specification validation functionality
"""

import json
import pytest
from pathlib import Path

from validate_spec import validate_specification, load_schema


class TestValidateSpec:
    """Tests for specification validation"""
    
    def test_load_schema_success(self):
        """Test successful schema loading"""
        schema = load_schema()
        
        assert isinstance(schema, dict)
        assert "$schema" in schema
        assert "title" in schema
        assert "properties" in schema
        assert "required" in schema
    
    def test_validate_specification_valid(self, temp_spec_file):
        """Test validation of valid specification"""
        schema = load_schema()
        
        is_valid, errors = validate_specification(temp_spec_file, schema)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_specification_missing_required_field(self, tmp_path):
        """Test validation with missing required field"""
        schema = load_schema()
        
        # Create spec missing required field
        invalid_spec = {
            "microservice_type": "test-api",
            "domain": "test-domain"
            # Missing module_type, tdd_tests, requirements, infrastructure, apis
        }
        
        spec_file = tmp_path / "invalid.json"
        spec_file.write_text(json.dumps(invalid_spec))
        
        is_valid, errors = validate_specification(spec_file, schema)
        
        assert is_valid is False
        assert len(errors) > 0
        assert any("required" in error.lower() for error in errors)
    
    def test_validate_specification_invalid_module_type(self, tmp_path, sample_spec_json):
        """Test validation with invalid module type"""
        schema = load_schema()
        
        # Create spec with invalid module_type
        invalid_spec = sample_spec_json.copy()
        invalid_spec["module_type"] = "INVALID_TYPE"
        
        spec_file = tmp_path / "invalid.json"
        spec_file.write_text(json.dumps(invalid_spec))
        
        is_valid, errors = validate_specification(spec_file, schema)
        
        assert is_valid is False
        assert len(errors) > 0
        assert any("enum" in error.lower() or "invalid_type" in error for error in errors)
    
    def test_validate_specification_invalid_test_name(self, tmp_path, sample_spec_json):
        """Test validation with invalid test name format"""
        schema = load_schema()
        
        # Create spec with invalid test name (not starting with test_)
        invalid_spec = sample_spec_json.copy()
        invalid_spec["tdd_tests"][0]["test_name"] = "invalid_test_name"
        
        spec_file = tmp_path / "invalid.json"
        spec_file.write_text(json.dumps(invalid_spec))
        
        is_valid, errors = validate_specification(spec_file, schema)
        
        assert is_valid is False
        assert len(errors) > 0
    
    def test_validate_specification_invalid_api_path(self, tmp_path, sample_spec_json):
        """Test validation with invalid API path format"""
        schema = load_schema()
        
        # Create spec with invalid API path (not versioned)
        invalid_spec = sample_spec_json.copy()
        invalid_spec["apis"]["endpoints"][0]["path"] = "/auth/register"  # Missing /api/v1/
        
        spec_file = tmp_path / "invalid.json"
        spec_file.write_text(json.dumps(invalid_spec))
        
        is_valid, errors = validate_specification(spec_file, schema)
        
        assert is_valid is False
        assert len(errors) > 0
    
    def test_validate_specification_invalid_json(self, tmp_path):
        """Test validation with invalid JSON syntax"""
        schema = load_schema()
        
        spec_file = tmp_path / "invalid.json"
        spec_file.write_text("{ invalid json syntax }")
        
        is_valid, errors = validate_specification(spec_file, schema)
        
        assert is_valid is False
        assert len(errors) > 0
        assert any("json" in error.lower() for error in errors)
    
    def test_validate_specification_file_not_found(self):
        """Test validation with non-existent file"""
        schema = load_schema()
        
        is_valid, errors = validate_specification(Path("nonexistent.json"), schema)
        
        assert is_valid is False
        assert len(errors) > 0
        assert any("not found" in error.lower() for error in errors)
    
    def test_validate_specification_custom_validation_test_naming(self, tmp_path, sample_spec_json):
        """Test custom validation for test naming convention"""
        schema = load_schema()
        
        # Create spec with test name not following convention
        invalid_spec = sample_spec_json.copy()
        invalid_spec["tdd_tests"][0]["test_name"] = "check_user_registration"
        
        spec_file = tmp_path / "invalid.json"
        spec_file.write_text(json.dumps(invalid_spec))
        
        is_valid, errors = validate_specification(spec_file, schema)
        
        assert is_valid is False
        assert any("test_name must start with 'test_'" in error for error in errors)
    
    def test_validate_specification_custom_validation_api_versioning(self, tmp_path, sample_spec_json):
        """Test custom validation for API versioning"""
        schema = load_schema()
        
        # Create spec with unversioned API path
        invalid_spec = sample_spec_json.copy()
        invalid_spec["apis"]["endpoints"][0]["path"] = "/auth/login"
        
        spec_file = tmp_path / "invalid.json"
        spec_file.write_text(json.dumps(invalid_spec))
        
        is_valid, errors = validate_specification(spec_file, schema)
        
        assert is_valid is False
        assert any("path must start with '/api/v'" in error for error in errors)
    
    def test_validate_specification_comprehensive_valid_spec(self, tmp_path):
        """Test validation with comprehensive valid specification"""
        schema = load_schema()
        
        # Create a comprehensive valid spec
        valid_spec = {
            "microservice_type": "comprehensive-test-api",
            "domain": "testing",
            "module_type": "CORE",
            "tdd_tests": [
                {
                    "test_name": "test_create_item_success",
                    "description": "Successfully create a new item with valid data",
                    "expected_behavior": "Returns 201 status with item ID"
                },
                {
                    "test_name": "test_get_item_by_id",
                    "description": "Retrieve item by valid ID",
                    "expected_behavior": "Returns 200 status with item data"
                }
            ],
            "requirements": {
                "performance": "< 100ms response time",
                "security": "JWT authentication, input validation",
                "integration": ["database", "cache"],
                "scalability": "Support 1000+ concurrent requests",
                "compliance": "GDPR compliant"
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
                        "path": "/api/v1/items",
                        "method": "POST",
                        "description": "Create new item"
                    },
                    {
                        "path": "/api/v1/items/{item_id}",
                        "method": "GET",
                        "description": "Get item by ID"
                    }
                ]
            }
        }
        
        spec_file = tmp_path / "valid.json"
        spec_file.write_text(json.dumps(valid_spec, indent=2))
        
        is_valid, errors = validate_specification(spec_file, schema)
        
        assert is_valid is True
        assert len(errors) == 0
