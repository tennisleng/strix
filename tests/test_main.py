"""Tests for strix.interface.main module."""

import pytest
from unittest.mock import patch, MagicMock

from strix.interface.main import validate_environment, check_docker_installed


class TestValidateEnvironment:
    """Test environment validation."""

    @patch.dict('os.environ', {}, clear=True)
    def test_missing_required_env_vars(self):
        """Test that missing required environment variables cause exit."""
        with patch('sys.exit') as mock_exit:
            with patch('strix.interface.main.console') as mock_console:
                validate_environment()
                mock_exit.assert_called_once_with(1)
                mock_console.print.assert_called()

    @patch.dict('os.environ', {'STRIX_LLM': 'openai/gpt-5', 'LLM_API_KEY': 'test-key'})
    def test_valid_environment(self):
        """Test that valid environment doesn't exit."""
        with patch('sys.exit') as mock_exit:
            validate_environment()
            mock_exit.assert_not_called()


class TestCheckDockerInstalled:
    """Test Docker installation check."""

    @patch('shutil.which')
    def test_docker_found(self, mock_which):
        """Test when Docker is installed."""
        mock_which.return_value = '/usr/bin/docker'
        with patch('sys.exit') as mock_exit:
            check_docker_installed()
            mock_exit.assert_not_called()

    @patch('shutil.which')
    def test_docker_not_found(self, mock_which):
        """Test when Docker is not installed."""
        mock_which.return_value = None
        with patch('sys.exit') as mock_exit:
            with patch('strix.interface.main.console') as mock_console:
                check_docker_installed()
                mock_exit.assert_called_once_with(1)
                mock_console.print.assert_called()
