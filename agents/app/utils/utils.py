from uuid import uuid4


def get_uuid() -> str:
    """Generate a UUID4 string"""
    return str(uuid4())