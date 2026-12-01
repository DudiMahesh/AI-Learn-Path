import re


COMMON_WEAK_PASSWORDS = {
    'password', 'password123', '12345678', '123456789', '1234567890',
    'qwerty123', 'admin123', 'letmein1', 'welcome1', 'iloveyou1', 'abc12345',
}


def validate_email(email):
    if not isinstance(email, str):
        return False
    cleaned = email.strip()
    if len(cleaned) > 255:
        return False
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", cleaned) is not None


def validate_password(password):
    return isinstance(password, str) and 8 <= len(password) <= 128


def validate_password_strength(password, require_strong=True):
    """Validate password length, common-password rejection, and complexity rules."""
    if not isinstance(password, str) or len(password) < 8:
        return False, "Password must be at least 8 characters"
    if len(password) > 128:
        return False, "Password must not exceed 128 characters"
    if not require_strong:
        return True, ""
    if password.strip().lower() in COMMON_WEAK_PASSWORDS:
        return False, "Password is too common; please choose a stronger password"
    if not re.search(r"[A-Z]", password):
        return False, "Password must include at least one uppercase letter"
    if not re.search(r"[a-z]", password):
        return False, "Password must include at least one lowercase letter"
    if not re.search(r"\d", password):
        return False, "Password must include at least one number"
    if not re.search(r"[^A-Za-z0-9\s]", password):
        return False, "Password must include at least one special character"
    return True, ""


def validate_registration(data, require_strong_password=True):
    if not isinstance(data, dict) or not data.get('email') or not data.get('password') or not data.get('name'):
        return False, "Missing required fields (name, email, password)"
    if not validate_email(data['email']):
        return False, "Invalid email format"
    ok_pw, msg_pw = validate_password_strength(data['password'], require_strong=require_strong_password)
    if not ok_pw:
        return False, msg_pw
    name = data['name'].strip() if isinstance(data['name'], str) else ''
    if len(name) < 2 or len(name) > 100:
        return False, "Name must be between 2 and 100 characters"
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
