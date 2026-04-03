"""
Domain validation utilities
"""
import re
from typing import Tuple


def validate_domain(domain: str) -> Tuple[bool, str]:
    """
    Validate domain name format

    Args:
        domain: Domain name to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not domain:
        return False, "Domain cannot be empty"

    # Remove trailing dot if present
    domain = domain.rstrip('.')

    # Check length
    if len(domain) > 253:
        return False, "Domain name is too long (max 253 characters)"

    # Domain regex pattern
    # Allows alphanumeric, hyphens, and dots
    pattern = r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?$'

    if not re.match(pattern, domain):
        return False, "Invalid domain format"

    # Check each label
    labels = domain.split('.')
    for label in labels:
        if len(label) > 63:
            return False, f"Label '{label}' is too long (max 63 characters)"
        if label.startswith('-') or label.endswith('-'):
            return False, f"Label '{label}' cannot start or end with hyphen"

    # Must have at least one dot (TLD)
    if '.' not in domain:
        return False, "Domain must include a TLD (e.g., .com, .org)"

    return True, ""


def normalize_domain(domain: str) -> str:
    """
    Normalize domain name (lowercase, remove trailing dot)

    Args:
        domain: Domain name to normalize

    Returns:
        Normalized domain name
    """
    return domain.lower().rstrip('.')
