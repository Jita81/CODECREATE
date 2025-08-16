"""
Tests for the main CodeCreate tool functionality
"""

import json
import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from codecreate_tool import (
    CodeCreateTool, 
    ModuleAnalyzer, 
    CodeGenerator, 
    CursorIntegration,
    ModuleSpec
)


class TestModuleAnalyzer:
    """Tests for ModuleAnalyzer class"""
    
    def test_analyze_module_spec_success(self, mock_anthropic_client, sample_module_spec):
        """Test successful module specification analysis"""
        analyzer = ModuleAnalyzer(mock_anthropic_client)
        
        result = analyzer.analyze_module_spec(sample_module_spec)
        
        assert isinstance(result, dict)
        assert "MISSING_IMPLEMENTATIONS" in result
        assert "TDD_GAPS" in result
        assert "ARCHITECTURE_RECOMMENDATIONS" in result
        assert "PRIORITY_ORDER" in result
        assert "INTEGRATION_POINTS" in result
        
        # Verify the client was called
        mock_anthropic_client.messages.create.assert_called_once()
    
    def test_analyze_module_spec_with_existing_code(self, mock_anthropic_client, sample_module_spec, tmp_path):
        """Test analysis with existing code"""
        analyzer = ModuleAnalyzer(mock_anthropic_client)
        
        # Create existing code file
        existing_code_path = tmp_path / "main.py"
        existing_code_path.write_text("# Existing code\nprint('Hello World')")
        
        result = analyzer.analyze_module_spec(sample_module_spec, existing_code_path)
        
        assert isinstance(result, dict)
        mock_anthropic_client.messages.create.assert_called_once()
        
        # Check that existing code was included in the prompt
        call_args = mock_anthropic_client.messages.create.call_args
        prompt = call_args[1]["messages"][0]["content"]
        assert "EXISTING CODE" in prompt
        assert "Hello World" in prompt
    
    def test_analyze_module_spec_api_error(self, sample_module_spec):
        """Test analysis when API call fails"""
        mock_client = Mock()
        mock_client.messages.create.side_effect = Exception("API Error")
        
        analyzer = ModuleAnalyzer(mock_client)
        result = analyzer.analyze_module_spec(sample_module_spec)
        
        assert "error" in result
        assert result["error"] == "API Error"
        assert "MISSING_IMPLEMENTATIONS" in result


class TestCodeGenerator:
    """Tests for CodeGenerator class"""
    
    def test_generate_module_code_success(self, mock_anthropic_client, sample_module_spec, sample_analysis_result, tmp_path, sample_generated_content):
        """Test successful code generation"""
        # Setup mock response with generated content
        mock_response = Mock()
        mock_content = Mock()
        mock_content.text = sample_generated_content
        mock_response.content = [mock_content]
        mock_anthropic_client.messages.create.return_value = mock_response
        
        generator = CodeGenerator(mock_anthropic_client)
        result = generator.generate_module_code(sample_module_spec, sample_analysis_result, tmp_path)
        
        assert result["success"] is True
        assert len(result["files_created"]) > 0
        assert "app/main.py" in result["files_created"]
        assert "app/models/user.py" in result["files_created"]
        assert "requirements.txt" in result["files_created"]
        
        # Verify files were actually created
        assert (tmp_path / "app" / "main.py").exists()
        assert (tmp_path / "app" / "models" / "user.py").exists()
        assert (tmp_path / "requirements.txt").exists()
    
    def test_generate_module_code_api_error(self, sample_module_spec, sample_analysis_result, tmp_path):
        """Test code generation when API call fails"""
        mock_client = Mock()
        mock_client.messages.create.side_effect = Exception("API Error")
        
        generator = CodeGenerator(mock_client)
        result = generator.generate_module_code(sample_module_spec, sample_analysis_result, tmp_path)
        
        assert result["success"] is False
        assert "error" in result
        assert result["error"] == "API Error"
    
    def test_parse_and_write_files(self, mock_anthropic_client, sample_generated_content, tmp_path):
        """Test parsing generated content and writing files"""
        generator = CodeGenerator(mock_anthropic_client)
        result = generator._parse_and_write_files(sample_generated_content, tmp_path)
        
        assert result["success"] is True
        assert len(result["files_created"]) == 3
        assert (tmp_path / "app" / "main.py").exists()
        assert (tmp_path / "app" / "models" / "user.py").exists()
        assert (tmp_path / "requirements.txt").exists()
        
        # Verify file contents
        main_content = (tmp_path / "app" / "main.py").read_text()
        assert "FastAPI" in main_content
        assert "health_check" in main_content


class TestCursorIntegration:
    """Tests for Cursor CLI integration"""
    
    @patch('subprocess.run')
    def test_is_cursor_available_true(self, mock_run):
        """Test Cursor CLI availability detection when available"""
        mock_run.return_value = Mock(returncode=0)
        
        assert CursorIntegration.is_cursor_available() is True
        mock_run.assert_called_once_with(['cursor', '--version'], 
                                       capture_output=True, text=True, timeout=10)
    
    @patch('subprocess.run')
    def test_is_cursor_available_false(self, mock_run):
        """Test Cursor CLI availability detection when not available"""
        mock_run.side_effect = FileNotFoundError()
        
        assert CursorIntegration.is_cursor_available() is False
    
    @patch('codecreate_tool.CursorIntegration.is_cursor_available')
    @patch('subprocess.run')
    def test_enhance_with_cursor_success(self, mock_run, mock_available, sample_module_spec, tmp_path):
        """Test successful Cursor enhancement"""
        mock_available.return_value = True
        mock_run.return_value = Mock(returncode=0, stderr="")
        
        result = CursorIntegration.enhance_with_cursor(tmp_path, sample_module_spec)
        
        assert result is True
        assert mock_run.call_count >= 3  # format, lint, optimize-imports
    
    @patch('codecreate_tool.CursorIntegration.is_cursor_available')
    def test_enhance_with_cursor_unavailable(self, mock_available, sample_module_spec, tmp_path):
        """Test Cursor enhancement when CLI unavailable"""
        mock_available.return_value = False
        
        result = CursorIntegration.enhance_with_cursor(tmp_path, sample_module_spec)
        
        assert result is False


class TestCodeCreateTool:
    """Tests for main CodeCreateTool class"""
    
    def test_init(self):
        """Test CodeCreateTool initialization"""
        tool = CodeCreateTool("test-api-key")
        
        assert tool.client is not None
        assert tool.analyzer is not None
        assert tool.generator is not None
        assert tool.results == []
    
    def test_load_module_spec_success(self, temp_spec_file):
        """Test successful module specification loading"""
        tool = CodeCreateTool("test-api-key")
        
        spec = tool.load_module_spec(temp_spec_file)
        
        assert isinstance(spec, ModuleSpec)
        assert spec.microservice_type == "user-authentication-api"
        assert spec.domain == "identity-management"
        assert spec.module_type == "CORE"
        assert len(spec.tdd_tests) == 2
    
    def test_load_module_spec_file_not_found(self):
        """Test loading non-existent specification file"""
        tool = CodeCreateTool("test-api-key")
        
        with pytest.raises(Exception):
            tool.load_module_spec(Path("nonexistent.json"))
    
    def test_load_module_spec_invalid_json(self, tmp_path):
        """Test loading invalid JSON specification"""
        invalid_spec = tmp_path / "invalid.json"
        invalid_spec.write_text("{ invalid json }")
        
        tool = CodeCreateTool("test-api-key")
        
        with pytest.raises(Exception):
            tool.load_module_spec(invalid_spec)
    
    @patch('codecreate_tool.CursorIntegration.enhance_with_cursor')
    def test_process_module_spec_success(self, mock_cursor, mock_anthropic_client, temp_spec_file):
        """Test successful module specification processing"""
        mock_cursor.return_value = True
        
        tool = CodeCreateTool("test-api-key")
        tool.client = mock_anthropic_client
        tool.analyzer = ModuleAnalyzer(mock_anthropic_client)
        tool.generator = CodeGenerator(mock_anthropic_client)
        
        # Mock generator response
        mock_response = Mock()
        mock_content = Mock()
        mock_content.text = "FILE: main.py\n```python\nprint('hello')\n```"
        mock_response.content = [mock_content]
        mock_anthropic_client.messages.create.return_value = mock_response
        
        result = tool.process_module_spec(temp_spec_file)
        
        assert result["success"] is True
        assert "spec_path" in result
        assert "module_type" in result
        assert "analysis" in result
        assert "generation_result" in result
        assert len(tool.results) == 1
    
    def test_process_module_spec_error(self, temp_spec_file):
        """Test module specification processing with error"""
        # Create a tool with invalid API key to trigger error
        tool = CodeCreateTool("invalid-key")
        
        result = tool.process_module_spec(temp_spec_file)
        
        assert result["success"] is False
        assert "error" in result
        assert len(tool.results) == 1
    
    def test_generate_github_report(self, mock_anthropic_client):
        """Test GitHub-formatted report generation"""
        tool = CodeCreateTool("test-api-key")
        
        # Add sample results
        tool.results = [
            {
                "success": True,
                "module_type": "user-auth-api",
                "domain": "identity",
                "output_directory": "/modules/identity/user-auth-api",
                "generation_result": {"files_created": ["main.py", "models.py"]},
                "cursor_enhanced": True
            },
            {
                "success": False,
                "module_type": "payment-api",
                "error": "API rate limit exceeded"
            }
        ]
        
        report = tool._generate_github_report()
        
        assert "## 🤖 CodeCreate Results" in report
        assert "**Modules Processed:** 2" in report
        assert "**Success:** 1" in report
        assert "**Failed:** 1" in report
        assert "user-auth-api" in report
        assert "payment-api" in report
        assert "API rate limit exceeded" in report
    
    def test_generate_markdown_report(self, mock_anthropic_client):
        """Test markdown report generation"""
        tool = CodeCreateTool("test-api-key")
        
        # Add sample results
        tool.results = [
            {
                "success": True,
                "module_type": "user-auth-api",
                "domain": "identity",
                "output_directory": "/modules/identity/user-auth-api",
                "generation_result": {"files_created": ["main.py"]}
            }
        ]
        
        report = tool._generate_markdown_report()
        
        assert "# CodeCreate Execution Report" in report
        assert "## Module: user-auth-api" in report
        assert "✅ Success" in report
        assert "`main.py`" in report
