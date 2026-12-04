MAX_LOCATION_LENGTH = 50


def validate_location(location, existing_locations):
    """Check a bin location. Returns (True, "") if valid, otherwise (False, message)."""
    location = location.strip()
    if location == "":
        return False, "Location cannot be empty"
    if location.isdigit():
        return False, "Location cannot be only numbers"
    if len(location) > MAX_LOCATION_LENGTH:
        return False, "Location is too long (maximum 50 characters)"
    existing = [name.strip().lower() for name in existing_locations]
    if location.lower() in existing:
        return False, "This location already exists"
    return True, ""
