import re


def validate_email(email):
    if not isinstance(email, str):
        return False
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()) is not None


def validate_password(password):
    return isinstance(password, str) and len(password) >= 8


def validate_registration(data):
    if not isinstance(data, dict) or not data.get('email') or not data.get('password') or not data.get('name'):
        return False, "Missing required fields (name, email, password)"
    if not validate_email(data['email']):
        return False, "Invalid email format"
    if not validate_password(data['password']):
        return False, "Password must be at least 8 characters"
    if not isinstance(data['name'], str) or len(data['name'].strip()) < 1:
        return False, "Invalid name"
    return True, ""


def validate_json_schema(data, required_fields=None, field_types=None, max_lengths=None):
    """Lightweight schema validator for POST/PUT JSON payloads."""
    if not isinstance(data, dict):
        return False, "Request body must be a JSON object"
    required_fields = required_fields or []
    field_types = field_types or {}
    max_lengths = max_lengths or {}

    for field in required_fields:
        val = data.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            return False, f"Field '{field}' is required"

    for field, expected_type in field_types.items():
        if field in data and data[field] is not None:
            if not isinstance(data[field], expected_type):
                return False, f"Field '{field}' has invalid type"

    for field, max_len in max_lengths.items():
        if field in data and isinstance(data[field], str) and len(data[field]) > max_len:
            return False, f"Field '{field}' exceeds max length of {max_len}"

    return True, ""
