#!/usr/bin/env python3
"""
Specification Validator for CodeCreate
Validates module specification JSON files against the schema
"""

import json
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Any

try:
    from jsonschema import validate, ValidationError, Draft7Validator
except ImportError:
    print("Error: jsonschema package not installed. Run: pip install jsonschema")
    sys.exit(1)


def load_schema() -> Dict[str, Any]:
    """Load the module specification schema"""
    schema_path = Path("schema/module-spec-schema.json")
    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")
    
    with open(schema_path, 'r') as f:
        return json.load(f)


def validate_specification(spec_path: Path, schema: Dict[str, Any]) -> tuple[bool, List[str]]:
    """Validate a specification file against the schema"""
    try:
        with open(spec_path, 'r') as f:
            spec_data = json.load(f)
        
        # Validate against schema
        validator = Draft7Validator(schema)
        errors = list(validator.iter_errors(spec_data))
        
        if errors:
            error_messages = []
            for error in errors:
                path = " -> ".join(str(p) for p in error.absolute_path)
                error_messages.append(f"Path: {path}, Error: {error.message}")
            return False, error_messages
        
        # Additional custom validations
        custom_errors = []
        
        # Check TDD test naming convention
        for i, test in enumerate(spec_data.get('tdd_tests', [])):
            if not test.get('test_name', '').startswith('test_'):
                custom_errors.append(f"TDD test {i}: test_name must start with 'test_'")
        
        # Check API path versioning
        for i, endpoint in enumerate(spec_data.get('apis', {}).get('endpoints', [])):
            path = endpoint.get('path', '')
            if not path.startswith('/api/v'):
                custom_errors.append(f"API endpoint {i}: path must start with '/api/v' for versioning")
        
        # Check integration consistency
        requirements_integration = set(spec_data.get('requirements', {}).get('integration', []))
        if 'database' not in [svc.replace('-', '') for svc in requirements_integration]:
            if spec_data.get('infrastructure', {}).get('database') != 'sqlite':
                custom_errors.append("Database integration should be listed in requirements.integration")
        
        if custom_errors:
            return False, custom_errors
        
        return True, []
        
    except json.JSONDecodeError as e:
        return False, [f"Invalid JSON: {str(e)}"]
    except FileNotFoundError:
        return False, [f"File not found: {spec_path}"]
    except Exception as e:
        return False, [f"Validation error: {str(e)}"]


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Validate CodeCreate module specifications")
    parser.add_argument("specs", nargs="+", help="Specification files to validate")
    parser.add_argument("--schema", help="Custom schema file path")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Load schema
    try:
        if args.schema:
            with open(args.schema, 'r') as f:
                schema = json.load(f)
        else:
            schema = load_schema()
    except Exception as e:
        print(f"Error loading schema: {e}")
        sys.exit(1)
    
    # Validate each specification
    all_valid = True
    
    for spec_file in args.specs:
        spec_path = Path(spec_file)
        
        print(f"\n📋 Validating: {spec_path}")
        
        is_valid, errors = validate_specification(spec_path, schema)
        
        if is_valid:
            print(f"✅ Valid specification")
            if args.verbose:
                # Load and show summary
                try:
                    with open(spec_path, 'r') as f:
                        spec = json.load(f)
                    print(f"   Module: {spec.get('microservice_type')}")
                    print(f"   Domain: {spec.get('domain')}")
                    print(f"   Type: {spec.get('module_type')}")
                    print(f"   Tests: {len(spec.get('tdd_tests', []))}")
                    print(f"   Endpoints: {len(spec.get('apis', {}).get('endpoints', []))}")
                except:
                    pass
        else:
            print(f"❌ Invalid specification")
            for error in errors:
                print(f"   • {error}")
            all_valid = False
    
    if all_valid:
        print(f"\n🎉 All {len(args.specs)} specifications are valid!")
        sys.exit(0)
    else:
        print(f"\n💥 Some specifications have errors. Please fix them before proceeding.")
        sys.exit(1)


if __name__ == "__main__":
    main()
