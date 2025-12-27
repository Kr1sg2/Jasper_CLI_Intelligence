"""
Permission validation system for Jasper CLI Coder.

Ensures all file operations are confined to approved paths.
Prevents reading/writing outside the project root.
"""

import os
from pathlib import Path
from typing import Optional, Set
from enum import Enum


class PermissionLevel(Enum):
    """Permission levels for path access."""
    ALLOWED = "allowed"
    DENIED = "denied"
    NEEDS_APPROVAL = "needs_approval"


class PermissionError(Exception):
    """Raised when a file operation is denied by permission system."""
    pass


class PermissionValidator:
    """
    Validates file paths against allowed project roots.
    
    Security rules:
    - All paths must be within an allowed root
    - Symlinks are resolved before validation
    - No escaping via .. or symlinks
    - Allowlist-based (deny by default)
    """
    
    def __init__(self, project_root: Optional[Path] = None):
        """
        Initialize permission validator.
        
        Args:
            project_root: Primary allowed path. Defaults to current directory.
        """
        self._allowed_roots: Set[Path] = set()
        
        # Set default project root
        if project_root is None:
            project_root = Path.cwd()
        
        # Resolve to absolute path
        self.project_root = project_root.resolve()
        self._allowed_roots.add(self.project_root)
    
    def add_allowed_root(self, path: Path) -> None:
        """
        Add a new allowed root path (requires explicit call).
        
        Args:
            path: Path to add to allowlist
            
        Note: This should only be called with explicit user approval.
        """
        resolved = path.resolve()
        self._allowed_roots.add(resolved)
    
    def get_allowed_roots(self) -> Set[Path]:
        """
        Get set of all allowed root paths.
        
        Returns:
            Set of allowed root paths
        """
        return self._allowed_roots.copy()
    
    def _resolve_path(self, path: Path) -> Path:
        """
        Resolve path to absolute, following symlinks.
        
        Args:
            path: Path to resolve
            
        Returns:
            Resolved absolute path
        """
        # Convert to absolute if relative
        if not path.is_absolute():
            path = Path.cwd() / path
        
        # Resolve symlinks and normalize
        return path.resolve()
    
    def _is_within_allowed_root(self, path: Path) -> bool:
        """
        Check if resolved path is within any allowed root.
        
        Args:
            path: Resolved absolute path to check
            
        Returns:
            True if within allowed root, False otherwise
        """
        for root in self._allowed_roots:
            try:
                # Check if path is relative to root (is_relative_to added in 3.9)
                path.relative_to(root)
                return True
            except ValueError:
                # Not relative to this root, try next
                continue
        
        return False
    
    def validate_path(self, path: Path, operation: str = "access") -> Path:
        """
        Validate that a path is allowed for the given operation.
        
        Args:
            path: Path to validate
            operation: Description of operation (for error messages)
            
        Returns:
            Resolved path if allowed
            
        Raises:
            PermissionError: If path is outside allowed roots
        """
        # Resolve path (follows symlinks, normalizes)
        resolved = self._resolve_path(path)
        
        # Check if within allowed root
        if not self._is_within_allowed_root(resolved):
            raise PermissionError(
                f"Permission denied: Cannot {operation} path outside project root.\n"
                f"Attempted path: {resolved}\n"
                f"Allowed roots: {', '.join(str(r) for r in self._allowed_roots)}\n"
                f"This is a security feature. To add this path, explicitly call "
                f"add_allowed_root() with user approval."
            )
        
        return resolved
    
    def validate_read(self, path: Path) -> Path:
        """
        Validate path for read operation.
        
        Args:
            path: Path to read
            
        Returns:
            Resolved path if allowed
            
        Raises:
            PermissionError: If read is not allowed
        """
        return self.validate_path(path, operation="read")
    
    def validate_write(self, path: Path) -> Path:
        """
        Validate path for write operation.
        
        Args:
            path: Path to write
            
        Returns:
            Resolved path if allowed
            
        Raises:
            PermissionError: If write is not allowed
        """
        return self.validate_path(path, operation="write")
    
    def validate_delete(self, path: Path) -> Path:
        """
        Validate path for delete operation.
        
        Args:
            path: Path to delete
            
        Returns:
            Resolved path if allowed
            
        Raises:
            PermissionError: If delete is not allowed
        """
        return self.validate_path(path, operation="delete")
    
    def is_allowed(self, path: Path) -> bool:
        """
        Check if path is allowed without raising exception.
        
        Args:
            path: Path to check
            
        Returns:
            True if allowed, False otherwise
        """
        try:
            self.validate_path(path)
            return True
        except PermissionError:
            return False


# Global default validator (can be overridden)
_default_validator: Optional[PermissionValidator] = None


def get_default_validator() -> PermissionValidator:
    """
    Get the default global permission validator.
    
    Returns:
        Default PermissionValidator instance
    """
    global _default_validator
    if _default_validator is None:
        _default_validator = PermissionValidator()
    return _default_validator


def set_default_validator(validator: PermissionValidator) -> None:
    """
    Set the default global permission validator.
    
    Args:
        validator: PermissionValidator to use as default
    """
    global _default_validator
    _default_validator = validator


def validate_path(path: Path, operation: str = "access") -> Path:
    """
    Validate path using default validator.
    
    Args:
        path: Path to validate
        operation: Description of operation
        
    Returns:
        Resolved path if allowed
        
    Raises:
        PermissionError: If path is not allowed
    """
    return get_default_validator().validate_path(path, operation)


def validate_read(path: Path) -> Path:
    """
    Validate read operation using default validator.
    
    Args:
        path: Path to read
        
    Returns:
        Resolved path if allowed
        
    Raises:
        PermissionError: If read is not allowed
    """
    return get_default_validator().validate_read(path)


def validate_write(path: Path) -> Path:
    """
    Validate write operation using default validator.
    
    Args:
        path: Path to write
        
    Returns:
        Resolved path if allowed
        
    Raises:
        PermissionError: If write is not allowed
    """
    return get_default_validator().validate_write(path)


def validate_delete(path: Path) -> Path:
    """
    Validate delete operation using default validator.
    
    Args:
        path: Path to delete
        
    Returns:
        Resolved path if allowed
        
    Raises:
        PermissionError: If delete is not allowed
    """
    return get_default_validator().validate_delete(path)
