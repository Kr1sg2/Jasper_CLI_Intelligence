"""
Tests for permission validation system.

Covers:
- Path validation within allowed roots
- Path validation outside allowed roots
- Symlink escape attempts
- Read/write/delete operations
- Multiple allowed roots
"""

import os
import pytest
from pathlib import Path
import tempfile
import shutil

from jasper.permissions import (
    PermissionValidator,
    PermissionError,
    get_default_validator,
    set_default_validator,
)


@pytest.fixture
def temp_project_root(tmp_path):
    """Create a temporary project root for testing."""
    project = tmp_path / "project"
    project.mkdir()
    return project


@pytest.fixture
def outside_root(tmp_path):
    """Create a directory outside the project root."""
    outside = tmp_path / "outside"
    outside.mkdir()
    return outside


@pytest.fixture
def validator(temp_project_root):
    """Create a validator with temp project root."""
    return PermissionValidator(temp_project_root)


class TestPermissionValidator:
    """Test suite for PermissionValidator."""
    
    def test_init_with_explicit_root(self, temp_project_root):
        """Test validator initialization with explicit root."""
        validator = PermissionValidator(temp_project_root)
        assert validator.project_root == temp_project_root.resolve()
        assert temp_project_root.resolve() in validator.get_allowed_roots()
    
    def test_init_with_default_root(self):
        """Test validator initialization with default (cwd) root."""
        validator = PermissionValidator()
        assert validator.project_root == Path.cwd().resolve()
    
    def test_allowed_path_inside_project(self, validator, temp_project_root):
        """Test that paths inside project root are allowed."""
        test_file = temp_project_root / "test.txt"
        resolved = validator.validate_path(test_file)
        assert resolved == test_file.resolve()
    
    def test_allowed_nested_path_inside_project(self, validator, temp_project_root):
        """Test that nested paths inside project root are allowed."""
        nested_dir = temp_project_root / "subdir" / "another"
        nested_dir.mkdir(parents=True)
        test_file = nested_dir / "test.txt"
        resolved = validator.validate_path(test_file)
        assert resolved == test_file.resolve()
    
    def test_denied_path_outside_project(self, validator, outside_root):
        """Test that paths outside project root are denied."""
        test_file = outside_root / "test.txt"
        with pytest.raises(PermissionError) as exc_info:
            validator.validate_path(test_file)
        assert "outside project root" in str(exc_info.value).lower()
        assert str(test_file.resolve()) in str(exc_info.value)
    
    def test_denied_path_parent_escape(self, validator, temp_project_root):
        """Test that .. cannot be used to escape project root."""
        # Try to escape via ../../../
        escape_path = temp_project_root / ".." / ".." / "outside.txt"
        with pytest.raises(PermissionError):
            validator.validate_path(escape_path)
    
    def test_denied_absolute_path_outside(self, validator, outside_root):
        """Test that absolute paths outside root are denied."""
        test_file = outside_root / "test.txt"
        with pytest.raises(PermissionError):
            validator.validate_path(test_file)
    
    def test_symlink_escape_attempt(self, validator, temp_project_root, outside_root):
        """Test that symlinks cannot be used to escape project root."""
        # Create a file outside the project
        outside_file = outside_root / "secret.txt"
        outside_file.write_text("secret data")
        
        # Create a symlink inside the project pointing outside
        symlink_path = temp_project_root / "link_to_outside"
        symlink_path.symlink_to(outside_file)
        
        # Should be denied because resolved path is outside
        with pytest.raises(PermissionError):
            validator.validate_path(symlink_path)
    
    def test_symlink_within_project_allowed(self, validator, temp_project_root):
        """Test that symlinks within project are allowed."""
        # Create a file inside the project
        real_file = temp_project_root / "real.txt"
        real_file.write_text("data")
        
        # Create a symlink inside the project pointing inside
        symlink_path = temp_project_root / "link"
        symlink_path.symlink_to(real_file)
        
        # Should be allowed because resolved path is inside
        resolved = validator.validate_path(symlink_path)
        assert resolved == real_file.resolve()
    
    def test_add_allowed_root(self, validator, outside_root):
        """Test adding additional allowed root."""
        # Initially denied
        test_file = outside_root / "test.txt"
        with pytest.raises(PermissionError):
            validator.validate_path(test_file)
        
        # Add to allowed roots
        validator.add_allowed_root(outside_root)
        
        # Now should be allowed
        resolved = validator.validate_path(test_file)
        assert resolved == test_file.resolve()
    
    def test_multiple_allowed_roots(self, temp_project_root, outside_root):
        """Test validator with multiple allowed roots."""
        validator = PermissionValidator(temp_project_root)
        validator.add_allowed_root(outside_root)
        
        # Both paths should be allowed
        project_file = temp_project_root / "project.txt"
        outside_file = outside_root / "outside.txt"
        
        validator.validate_path(project_file)  # Should not raise
        validator.validate_path(outside_file)  # Should not raise
    
    def test_validate_read(self, validator, temp_project_root):
        """Test validate_read method."""
        test_file = temp_project_root / "test.txt"
        resolved = validator.validate_read(test_file)
        assert resolved == test_file.resolve()
    
    def test_validate_write(self, validator, temp_project_root):
        """Test validate_write method."""
        test_file = temp_project_root / "test.txt"
        resolved = validator.validate_write(test_file)
        assert resolved == test_file.resolve()
    
    def test_validate_delete(self, validator, temp_project_root):
        """Test validate_delete method."""
        test_file = temp_project_root / "test.txt"
        resolved = validator.validate_delete(test_file)
        assert resolved == test_file.resolve()
    
    def test_is_allowed_returns_true_for_allowed(self, validator, temp_project_root):
        """Test is_allowed returns True for allowed paths."""
        test_file = temp_project_root / "test.txt"
        assert validator.is_allowed(test_file) is True
    
    def test_is_allowed_returns_false_for_denied(self, validator, outside_root):
        """Test is_allowed returns False for denied paths."""
        test_file = outside_root / "test.txt"
        assert validator.is_allowed(test_file) is False
    
    def test_relative_path_resolution(self, validator, temp_project_root):
        """Test that relative paths are resolved correctly."""
        # Change to project directory
        original_cwd = Path.cwd()
        try:
            os.chdir(temp_project_root)
            
            # Relative path should be resolved relative to cwd
            relative_path = Path("subdir/test.txt")
            resolved = validator.validate_path(relative_path)
            
            expected = (temp_project_root / "subdir/test.txt").resolve()
            assert resolved == expected
        finally:
            os.chdir(original_cwd)
    
    def test_permission_error_message_includes_details(self, validator, outside_root):
        """Test that PermissionError includes helpful details."""
        test_file = outside_root / "test.txt"
        
        with pytest.raises(PermissionError) as exc_info:
            validator.validate_path(test_file, operation="read")
        
        error_msg = str(exc_info.value)
        assert "read" in error_msg.lower()
        assert str(test_file.resolve()) in error_msg
        assert "allowed roots" in error_msg.lower()


class TestGlobalValidator:
    """Test global default validator functions."""
    
    def test_get_default_validator(self):
        """Test getting default global validator."""
        validator = get_default_validator()
        assert isinstance(validator, PermissionValidator)
        assert validator.project_root == Path.cwd().resolve()
    
    def test_set_default_validator(self, temp_project_root):
        """Test setting default global validator."""
        custom_validator = PermissionValidator(temp_project_root)
        set_default_validator(custom_validator)
        
        retrieved = get_default_validator()
        assert retrieved is custom_validator
        assert retrieved.project_root == temp_project_root.resolve()
        
        # Reset for other tests
        set_default_validator(PermissionValidator())
    
    def test_module_level_validate_functions(self, temp_project_root):
        """Test module-level validate functions use default validator."""
        from jasper.permissions import validate_path, validate_read, validate_write, validate_delete
        
        # Set custom validator
        custom_validator = PermissionValidator(temp_project_root)
        set_default_validator(custom_validator)
        
        try:
            # Test that module functions use the custom validator
            test_file = temp_project_root / "test.txt"
            
            validate_path(test_file)  # Should not raise
            validate_read(test_file)  # Should not raise
            validate_write(test_file)  # Should not raise
            validate_delete(test_file)  # Should not raise
        finally:
            # Reset
            set_default_validator(PermissionValidator())


class TestEdgeCase:
    """Test edge cases and corner scenarios."""
    
    def test_root_itself_is_allowed(self, validator, temp_project_root):
        """Test that project root itself is allowed."""
        resolved = validator.validate_path(temp_project_root)
        assert resolved == temp_project_root.resolve()
    
    def test_deeply_nested_path(self, validator, temp_project_root):
        """Test deeply nested paths."""
        deep_path = temp_project_root
        for i in range(10):
            deep_path = deep_path / f"level{i}"
        
        deep_path.mkdir(parents=True)
        test_file = deep_path / "test.txt"
        
        resolved = validator.validate_path(test_file)
        assert resolved == test_file.resolve()
    
    def test_special_characters_in_path(self, validator, temp_project_root):
        """Test paths with special characters."""
        special_dir = temp_project_root / "dir with spaces & chars"
        special_dir.mkdir()
        test_file = special_dir / "file-name_123.txt"
        
        resolved = validator.validate_path(test_file)
        assert resolved == test_file.resolve()
    
    def test_nonexistent_path_still_validated(self, validator, temp_project_root):
        """Test that nonexistent paths are still validated."""
        # Permission check should work even if file doesn't exist yet
        nonexistent = temp_project_root / "nonexistent" / "file.txt"
        
        # Should validate successfully (path is within allowed root)
        resolved = validator.validate_path(nonexistent)
        assert resolved == nonexistent.resolve()
