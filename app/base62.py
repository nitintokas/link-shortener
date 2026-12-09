ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode(value: int) -> str:
    if value < 0:
        raise ValueError("value must be non-negative")
    if value == 0:
        return ALPHABET[0]
    chars: list[str] = []
    while value:
        value, remainder = divmod(value, 62)
        chars.append(ALPHABET[remainder])
    return "".join(reversed(chars))
