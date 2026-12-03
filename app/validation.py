def normalize_email_value(value: object) -> object:
    if isinstance(value, str):
        return value.strip().lower()
    return value


def normalize_name_value(value: str) -> str:
    name = value.strip()
    if not name:
        raise ValueError("Name must not be blank.")
    return name
