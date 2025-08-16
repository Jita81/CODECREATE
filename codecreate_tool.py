#!/usr/bin/env python3
"""
CodeCreate - AI-Powered Module Generator
Automatically generates and updates code modules based on JSON specifications
using Claude AI and the Standardized Modules Framework.
"""

import json
import os
import sys
import subprocess
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import traceback

try:
    import anthropic
    from anthropic import Anthropic
except ImportError:
    print("Error: anthropic package not installed. Run: pip install anthropic")
    sys.exit(1)

try:
    import click
    from jsonschema import validate, ValidationError
    from pydantic import BaseModel, Field
except ImportError:
    print("Error: Required packages not installed. Run: pip install click jsonschema pydantic")
    sys.exit(1)


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('codecreate_logs.txt'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class TDDTest:
    """Represents a TDD test specification"""
    test_name: str
    description: str
    expected_behavior: str


@dataclass
class ModuleRequirements:
    """Module requirements specification"""
    performance: str
    security: str
    integration: List[str]
    scalability: str
    compliance: str


@dataclass
class Infrastructure:
    """Infrastructure configuration"""
    database: str
    cache: str
    message_queue: str
    monitoring: List[str]


@dataclass
class APIEndpoint:
    """API endpoint specification"""
    path: str
    method: str
    description: str
    authentication: bool = True  # Optional field, defaults to True


@dataclass
class ModuleSpec:
    """Complete module specification"""
    microservice_type: str
    domain: str
    module_type: str
    tdd_tests: List[TDDTest]
    requirements: ModuleRequirements
    infrastructure: Infrastructure
    apis: Dict[str, List[APIEndpoint]]


class ModuleAnalyzer:
    """Analyzes module specifications and determines what needs to be created/updated"""
    
    def __init__(self, anthropic_client: Anthropic):
        self.client = anthropic_client
        # ROUND 1 PROVEN: Best performing setup (28% detection)
        self.config = {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 45000,  # Claude 4 supports much higher token limits
            "temperature": 0.3,
            "max_file_size_kb": 2000,  # ROUND 1: Increased file size limit (800KB -> 2MB)
            "max_workers": 1,  # ROUND 1: Reduced workers to avoid rate limiting
            "cache_enabled": True,
            "chunk_size_lines": 200,  # ROUND 1: Chunk large files for analysis
            "max_retries": 3,  # ROUND 1: Add retry logic
            "retry_delay": 2,  # ROUND 1: Base delay in seconds
            "sequential_perspectives": False,  # ROUND 1: Original parallel processing
        }
        self.max_tokens = self.config["max_tokens"]
        
    def analyze_module_spec(self, spec: ModuleSpec, existing_code_path: Optional[Path] = None) -> Dict[str, Any]:
        """Analyze module specification and determine what needs to be implemented"""
        
        existing_code = ""
        if existing_code_path and existing_code_path.exists():
            try:
                existing_code = existing_code_path.read_text()
            except Exception as e:
                logger.warning(f"Could not read existing code: {e}")
        
        analysis_prompt = f"""
        You are an expert software architect analyzing a module specification for TDD compliance and completeness.
        
        MODULE SPECIFICATION:
        {json.dumps(asdict(spec), indent=2)}
        
        EXISTING CODE (if any):
        {existing_code[:8000]}  # Truncate for token limits
        
        Please analyze this specification and provide:
        
        1. MISSING_IMPLEMENTATIONS: List what code components need to be created/updated
        2. TDD_GAPS: Identify which TDD tests are not covered by existing code
        3. ARCHITECTURE_RECOMMENDATIONS: Suggest optimal file structure and patterns
        4. PRIORITY_ORDER: Order of implementation (critical to nice-to-have)
        5. INTEGRATION_POINTS: How this module should integrate with existing systems
        
        Focus on:
        - TDD test coverage and implementation
        - Security requirements compliance
        - Performance requirements
        - API endpoint implementation
        - Infrastructure integration
        - Code quality and maintainability
        
        Respond in JSON format with clear, actionable recommendations.
        """
        
        try:
            response = self.client.messages.create(
                model=self.config["model"],
                max_tokens=self.config["max_tokens"],
                temperature=self.config["temperature"],
                messages=[{
                    "role": "user",
                    "content": analysis_prompt
                }],
                stream=False,
                timeout=600  # 10 minute timeout
            )
            
            # Extract JSON from response
            content = response.content[0].text
            # Try to find JSON in the response
            start_idx = content.find('{')
            end_idx = content.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_content = content[start_idx:end_idx]
                return json.loads(json_content)
            else:
                # Fallback: return structured analysis
                return {
                    "MISSING_IMPLEMENTATIONS": ["Full module implementation needed"],
                    "TDD_GAPS": [test.test_name for test in spec.tdd_tests],
                    "ARCHITECTURE_RECOMMENDATIONS": ["Standard microservice structure"],
                    "PRIORITY_ORDER": ["Tests", "Core logic", "API endpoints", "Infrastructure"],
                    "INTEGRATION_POINTS": spec.requirements.integration,
                    "raw_response": content
                }
                
        except Exception as e:
            logger.error(f"Error analyzing module specification: {e}")
            return {
                "error": str(e),
                "MISSING_IMPLEMENTATIONS": ["Analysis failed - manual review needed"],
                "TDD_GAPS": [],
                "ARCHITECTURE_RECOMMENDATIONS": [],
                "PRIORITY_ORDER": [],
                "INTEGRATION_POINTS": []
            }


class CodeGenerator:
    """Generates code using Claude AI and Cursor CLI"""
    
    def __init__(self, anthropic_client: Anthropic):
        self.client = anthropic_client
        # ROUND 1 PROVEN: Best performing setup (28% detection)
        self.config = {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 45000,  # Claude 4 supports much higher token limits
            "temperature": 0.3,
            "max_file_size_kb": 2000,  # ROUND 1: Increased file size limit (800KB -> 2MB)
            "max_workers": 1,  # ROUND 1: Reduced workers to avoid rate limiting
            "cache_enabled": True,
            "chunk_size_lines": 200,  # ROUND 1: Chunk large files for analysis
            "max_retries": 3,  # ROUND 1: Add retry logic
            "retry_delay": 2,  # ROUND 1: Base delay in seconds
            "sequential_perspectives": False,  # ROUND 1: Original parallel processing
        }
        self.max_tokens = self.config["max_tokens"]
        
    def generate_module_code(self, spec: ModuleSpec, analysis: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
        """Generate complete module code based on specification and analysis"""
        
        generation_prompt = f"""
        You are an expert software engineer implementing a complete microservice module.
        
        MODULE SPECIFICATION:
        {json.dumps(asdict(spec), indent=2)}
        
        ANALYSIS RESULTS:
        {json.dumps(analysis, indent=2)}
        
        Generate a complete, production-ready implementation including:
        
        1. **TDD Tests** - Implement ALL specified tests with proper assertions
        2. **Core Application Logic** - Business logic that makes tests pass
        3. **API Endpoints** - RESTful APIs with proper validation and error handling
        4. **Database Models** - Proper ORM/database integration
        5. **Configuration** - Environment variables, settings, dependencies
        6. **Infrastructure** - Docker, CI/CD, monitoring setup
        7. **Documentation** - README, API docs, setup instructions
        
        REQUIREMENTS:
        - Follow TDD principles strictly
        - Implement security requirements (bcrypt, JWT, rate limiting)
        - Meet performance requirements (< 200ms response times)
        - Include proper error handling and logging
        - Add comprehensive input validation
        - Follow clean architecture patterns
        - Include integration tests
        - Add health check endpoints
        - Implement graceful shutdown
        
        TECHNOLOGY STACK:
        - Language: Python (FastAPI framework)
        - Database: {spec.infrastructure.database}
        - Cache: {spec.infrastructure.cache}
        - Message Queue: {spec.infrastructure.message_queue}
        - Monitoring: {', '.join(spec.infrastructure.monitoring)}
        
        Provide the complete file structure and implementation. Format as:
        
        FILE: path/to/file.py
        ```python
        # Complete file contents
        ```
        
        FILE: path/to/another/file.py
        ```python
        # Complete file contents
        ```
        
        Generate ALL necessary files for a complete, working implementation.
        """
        
        try:
            response = self.client.messages.create(
                model=self.config["model"],
                max_tokens=self.config["max_tokens"],
                temperature=self.config["temperature"],
                messages=[{
                    "role": "user",
                    "content": generation_prompt
                }],
                stream=False,
                timeout=600  # 10 minute timeout
            )
            
            content = response.content[0].text
            return self._parse_and_write_files(content, output_dir)
            
        except Exception as e:
            logger.error(f"Error generating module code: {e}")
            return {"error": str(e), "files_created": [], "success": False}
    
    def _parse_and_write_files(self, content: str, output_dir: Path) -> Dict[str, Any]:
        """Parse generated content and write files to disk"""
        
        files_created = []
        current_file = None
        current_content = []
        in_code_block = False
        
        lines = content.split('\n')
        
        for line in lines:
            if line.startswith('FILE: '):
                # Save previous file if exists
                if current_file and current_content:
                    self._write_file(output_dir / current_file, '\n'.join(current_content))
                    files_created.append(str(current_file))
                
                # Start new file
                current_file = line[6:].strip()
                current_content = []
                in_code_block = False
                
            elif line.startswith('```'):
                in_code_block = not in_code_block
                if not in_code_block and current_file:
                    # End of code block - save file
                    self._write_file(output_dir / current_file, '\n'.join(current_content))
                    files_created.append(str(current_file))
                    current_file = None
                    current_content = []
                    
            elif in_code_block and current_file:
                current_content.append(line)
        
        # Save last file if exists
        if current_file and current_content:
            self._write_file(output_dir / current_file, '\n'.join(current_content))
            files_created.append(str(current_file))
        
        return {
            "files_created": files_created,
            "success": len(files_created) > 0,
            "output_directory": str(output_dir)
        }
    
    def _write_file(self, file_path: Path, content: str):
        """Write content to file, creating directories as needed"""
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content)
        logger.info(f"Created file: {file_path}")


class CursorIntegration:
    """Integrates with Cursor CLI for advanced code generation and editing"""
    
    @staticmethod
    def is_cursor_available() -> bool:
        """Check if Cursor CLI is available"""
        try:
            result = subprocess.run(['cursor', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    @staticmethod
    def enhance_with_cursor(project_path: Path, spec: ModuleSpec) -> bool:
        """Use Cursor CLI to enhance generated code"""
        if not CursorIntegration.is_cursor_available():
            logger.warning("Cursor CLI not available - skipping enhancement")
            return False
        
        try:
            # Use Cursor CLI to refactor and improve the generated code
            cursor_commands = [
                # Format code
                ['cursor', str(project_path), '--format'],
                # Run linting
                ['cursor', str(project_path), '--lint'],
                # Optimize imports
                ['cursor', str(project_path), '--optimize-imports'],
            ]
            
            for cmd in cursor_commands:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if result.returncode != 0:
                    logger.warning(f"Cursor command failed: {cmd}, {result.stderr}")
            
            logger.info("Enhanced code with Cursor CLI")
            return True
            
        except Exception as e:
            logger.error(f"Error enhancing with Cursor: {e}")
            return False


class CodeCreateTool:
    """Main CodeCreate tool orchestrator"""
    
    def __init__(self, anthropic_api_key: str):
        self.client = Anthropic(api_key=anthropic_api_key)
        self.analyzer = ModuleAnalyzer(self.client)
        self.generator = CodeGenerator(self.client)
        self.results = []
        
    def load_module_spec(self, spec_path: Path) -> ModuleSpec:
        """Load and validate module specification from JSON file"""
        try:
            with open(spec_path, 'r') as f:
                data = json.load(f)
            
            # Convert nested dictionaries to dataclasses
            tdd_tests = [TDDTest(**test) for test in data['tdd_tests']]
            requirements = ModuleRequirements(**data['requirements'])
            infrastructure = Infrastructure(**data['infrastructure'])
            
            # Handle APIs endpoints
            endpoints = []
            if 'apis' in data and 'endpoints' in data['apis']:
                endpoints = [APIEndpoint(**ep) for ep in data['apis']['endpoints']]
            
            spec = ModuleSpec(
                microservice_type=data['microservice_type'],
                domain=data['domain'],
                module_type=data['module_type'],
                tdd_tests=tdd_tests,
                requirements=requirements,
                infrastructure=infrastructure,
                apis={'endpoints': endpoints}
            )
            
            logger.info(f"Loaded module specification: {spec.microservice_type}")
            return spec
            
        except Exception as e:
            logger.error(f"Error loading module specification from {spec_path}: {e}")
            raise
    
    def process_module_spec(self, spec_path: Path, force_regenerate: bool = False) -> Dict[str, Any]:
        """Process a single module specification"""
        try:
            # Load specification
            spec = self.load_module_spec(spec_path)
            
            # Determine output directory
            output_dir = Path(f"modules/{spec.domain}/{spec.microservice_type}")
            
            # Check if module already exists
            existing_code_path = output_dir / "main.py"
            if existing_code_path.exists() and not force_regenerate:
                logger.info(f"Module exists at {output_dir}, analyzing for updates...")
            else:
                logger.info(f"Creating new module at {output_dir}")
            
            # Analyze what needs to be implemented
            logger.info("Analyzing module specification...")
            analysis = self.analyzer.analyze_module_spec(spec, existing_code_path)
            
            # Generate code
            logger.info("Generating module code...")
            generation_result = self.generator.generate_module_code(spec, analysis, output_dir)
            
            # Enhance with Cursor if available
            logger.info("Enhancing code with Cursor CLI...")
            cursor_enhanced = CursorIntegration.enhance_with_cursor(output_dir, spec)
            
            result = {
                "spec_path": str(spec_path),
                "module_type": spec.microservice_type,
                "domain": spec.domain,
                "output_directory": str(output_dir),
                "analysis": analysis,
                "generation_result": generation_result,
                "cursor_enhanced": cursor_enhanced,
                "success": generation_result.get("success", False)
            }
            
            self.results.append(result)
            return result
            
        except Exception as e:
            logger.error(f"Error processing module spec {spec_path}: {e}")
            traceback.print_exc()
            
            error_result = {
                "spec_path": str(spec_path),
                "error": str(e),
                "success": False
            }
            self.results.append(error_result)
            return error_result
    
    def generate_report(self, output_format: str = "markdown") -> str:
        """Generate a report of the CodeCreate run"""
        if output_format == "github":
            return self._generate_github_report()
        elif output_format == "json":
            return json.dumps(self.results, indent=2)
        else:
            return self._generate_markdown_report()
    
    def _generate_github_report(self) -> str:
        """Generate GitHub-formatted report"""
        successful = [r for r in self.results if r.get("success")]
        failed = [r for r in self.results if not r.get("success")]
        
        report = f"""## 🤖 CodeCreate Results

**Modules Processed:** {len(self.results)} | **Success:** {len(successful)} | **Failed:** {len(failed)}

"""
        
        if successful:
            report += "### ✅ Successfully Generated/Updated\n\n"
            for result in successful:
                files_count = len(result.get("generation_result", {}).get("files_created", []))
                report += f"- **{result['module_type']}** (`{result['domain']}`)\n"
                report += f"  - 📁 Output: `{result['output_directory']}`\n"
                report += f"  - 📄 Files: {files_count} created/updated\n"
                report += f"  - 🎯 Cursor Enhanced: {'✅' if result.get('cursor_enhanced') else '❌'}\n\n"
        
        if failed:
            report += "### ❌ Failed to Process\n\n"
            for result in failed:
                report += f"- **{result.get('module_type', 'Unknown')}** - {result.get('error', 'Unknown error')}\n"
        
        report += "\n---\n*Generated by CodeCreate v1.0.0*"
        return report
    
    def _generate_markdown_report(self) -> str:
        """Generate detailed markdown report"""
        report = "# CodeCreate Execution Report\n\n"
        
        for result in self.results:
            report += f"## Module: {result.get('module_type', 'Unknown')}\n\n"
            report += f"- **Domain:** {result.get('domain', 'N/A')}\n"
            report += f"- **Status:** {'✅ Success' if result.get('success') else '❌ Failed'}\n"
            report += f"- **Output Directory:** `{result.get('output_directory', 'N/A')}`\n\n"
            
            if result.get("success"):
                files = result.get("generation_result", {}).get("files_created", [])
                if files:
                    report += "### Generated Files:\n\n"
                    for file in files:
                        report += f"- `{file}`\n"
                    report += "\n"
            
            if result.get("error"):
                report += f"### Error:\n```\n{result['error']}\n```\n\n"
        
        return report


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="CodeCreate - AI-Powered Module Generator")
    parser.add_argument("--specs", required=True, 
                       help="Comma-separated list of module specification JSON files")
    parser.add_argument("--output-format", choices=["markdown", "json", "github"], 
                       default="markdown", help="Output format for reports")
    parser.add_argument("--force-regenerate", action="store_true",
                       help="Force regenerate existing modules")
    
    args = parser.parse_args()
    
    # Get API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not set")
        sys.exit(1)
    
    # Initialize CodeCreate tool
    tool = CodeCreateTool(api_key)
    
    # Process each specification file
    spec_files = [f.strip() for f in args.specs.split(',') if f.strip()]
    
    for spec_file in spec_files:
        spec_path = Path(spec_file)
        if not spec_path.exists():
            logger.error(f"Specification file not found: {spec_path}")
            continue
        
        logger.info(f"Processing module specification: {spec_path}")
        tool.process_module_spec(spec_path, args.force_regenerate)
    
    # Generate and save report
    report = tool.generate_report(args.output_format)
    
    report_filename = "codecreate_report.md"
    with open(report_filename, 'w') as f:
        f.write(report)
    
    print(f"CodeCreate completed. Report saved to {report_filename}")
    
    # Print summary
    successful = sum(1 for r in tool.results if r.get("success"))
    total = len(tool.results)
    print(f"Summary: {successful}/{total} modules processed successfully")
    
    # Exit with error code if any failures
    if successful < total:
        sys.exit(1)


if __name__ == "__main__":
    main()
