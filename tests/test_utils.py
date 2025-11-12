"""Tests for strix.interface.utils module."""

import pytest
from unittest.mock import Mock, patch

from strix.interface.utils import (
    format_token_count,
    get_severity_color,
    generate_run_name,
    sanitize_name,
    derive_repo_base_name,
    derive_local_base_name,
    infer_target_type,
)


class TestFormatTokenCount:
    """Test token count formatting."""

    def test_format_small_numbers(self):
        """Test formatting of small token counts."""
        assert format_token_count(42) == "42"
        assert format_token_count(999) == "999"

    def test_format_thousands(self):
        """Test formatting of thousand-level token counts."""
        assert format_token_count(1500) == "1.5K"
        assert format_token_count(2500) == "2.5K"

    def test_format_millions(self):
        """Test formatting of million-level token counts."""
        assert format_token_count(1_500_000) == "1.5M"
        assert format_token_count(2_500_000) == "2.5M"

    def test_format_float_input(self):
        """Test that float inputs are converted to int."""
        assert format_token_count(1500.7) == "1.5K"


class TestGetSeverityColor:
    """Test severity color mapping."""

    def test_known_severities(self):
        """Test known severity levels return correct colors."""
        assert get_severity_color("critical") == "#dc2626"
        assert get_severity_color("high") == "#ea580c"
        assert get_severity_color("medium") == "#d97706"
        assert get_severity_color("low") == "#65a30d"
        assert get_severity_color("info") == "#0284c7"

    def test_unknown_severity(self):
        """Test unknown severity returns default color."""
        assert get_severity_color("unknown") == "#6b7280"
        assert get_severity_color("") == "#6b7280"


class TestGenerateRunName:
    """Test run name generation."""

    @patch('strix.interface.utils.secrets.token_hex')
    def test_generate_run_name(self, mock_token_hex):
        """Test that run names are generated with timestamp and random token."""
        mock_token_hex.return_value = "abcd1234"
        with patch('strix.interface.utils.datetime') as mock_datetime:
            mock_datetime.now.return_value.strftime.return_value = "20241112_143000"
            result = generate_run_name()
            assert "20241112_143000_abcd1234" in result


class TestSanitizeName:
    """Test name sanitization."""

    def test_sanitize_basic_name(self):
        """Test basic name sanitization."""
        assert sanitize_name("hello-world") == "hello-world"
        assert sanitize_name("Hello World") == "Hello_World"

    def test_sanitize_special_chars(self):
        """Test sanitization of special characters."""
        assert sanitize_name("hello/world\\test") == "hello_world_test"
        assert sanitize_name("test@#$%^&*()") == "test__________"

    def test_sanitize_empty_string(self):
        """Test sanitization of empty string."""
        assert sanitize_name("") == ""


class TestDeriveRepoBaseName:
    """Test repository base name derivation."""

    def test_github_https_url(self):
        """Test derivation from GitHub HTTPS URL."""
        result = derive_repo_base_name("https://github.com/user/repo.git")
        assert result == "repo"

    def test_github_ssh_url(self):
        """Test derivation from GitHub SSH URL."""
        result = derive_repo_base_name("git@github.com:user/repo.git")
        assert result == "repo"

    def test_gitlab_url(self):
        """Test derivation from GitLab URL."""
        result = derive_repo_base_name("https://gitlab.com/user/project.git")
        assert result == "project"

    def test_url_without_extension(self):
        """Test URL without .git extension."""
        result = derive_repo_base_name("https://github.com/user/repo")
        assert result == "repo"


class TestDeriveLocalBaseName:
    """Test local path base name derivation."""

    def test_simple_path(self):
        """Test derivation from simple path."""
        result = derive_local_base_name("/path/to/project")
        assert result == "project"

    def test_relative_path(self):
        """Test derivation from relative path."""
        result = derive_local_base_name("./my-project")
        assert result == "my-project"

    def test_current_dir(self):
        """Test derivation from current directory."""
        result = derive_local_base_name(".")
        assert result == "strix"  # This might vary based on actual directory

    def test_path_with_extension(self):
        """Test derivation from path with extension."""
        result = derive_local_base_name("/path/to/file.txt")
        assert result == "file.txt"


class TestInferTargetType:
    """Test target type inference."""

    def test_infer_url_target(self):
        """Test inference of URL targets."""
        target_type, details = infer_target_type("https://example.com")
        assert target_type == "url"
        assert details["target_url"] == "https://example.com"

    def test_infer_github_repo(self):
        """Test inference of GitHub repository."""
        target_type, details = infer_target_type("https://github.com/user/repo")
        assert target_type == "repository"
        assert details["target_repo"] == "https://github.com/user/repo"

    def test_infer_local_directory(self):
        """Test inference of local directory."""
        with patch('strix.interface.utils.Path.exists') as mock_exists:
            mock_exists.return_value = True
            with patch('strix.interface.utils.Path.is_dir') as mock_is_dir:
                mock_is_dir.return_value = True
                target_type, details = infer_target_type("./my-project")
                assert target_type == "local_code"
                assert details["target_path"] == "./my-project"

    def test_infer_domain(self):
        """Test inference of domain name."""
        target_type, details = infer_target_type("example.com")
        assert target_type == "domain"
        assert details["target_domain"] == "example.com"

    def test_invalid_target(self):
        """Test that invalid targets raise ValueError."""
        with pytest.raises(ValueError, match="Could not infer target type"):
            infer_target_type("invalid-target-12345")
