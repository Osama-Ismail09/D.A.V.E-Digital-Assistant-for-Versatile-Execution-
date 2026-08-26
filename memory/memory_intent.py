import re


_MEMORY_PATTERNS = (
    r"^\s*remember\s+that\s+(.+?)\s*$",
    r"^\s*please\s+remember\s+that\s+(.+?)\s*$",
    r"^\s*i\s+want\s+you\s+to\s+remember\s+that\s+(.+?)\s*$",
    r"^\s*i'd\s+like\s+you\s+to\s+remember\s+that\s+(.+?)\s*$",
    r"^\s*i\s+would\s+like\s+you\s+to\s+remember\s+that\s+(.+?)\s*$",
)


def extract_explicit_memory_statement(
    prompt: str,
) -> str | None:
    for pattern in _MEMORY_PATTERNS:
        match = re.match(
            pattern,
            prompt,
            flags=re.IGNORECASE,
        )

        if match:
            statement = match.group(1).strip()

            if statement:
                return statement

    return None