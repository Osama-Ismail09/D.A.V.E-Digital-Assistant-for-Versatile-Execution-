import re


_MULTISPACE_PATTERN = re.compile(r"[ \t]+")
_MULTI_BLANK_LINE_PATTERN = re.compile(r"\n{3,}")


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    lines: list[str] = []

    for line in text.split("\n"):
        cleaned_line = _MULTISPACE_PATTERN.sub(
            " ",
            line,
        ).strip()

        lines.append(cleaned_line)

    normalized = "\n".join(lines)

    normalized = _MULTI_BLANK_LINE_PATTERN.sub(
        "\n\n",
        normalized,
    )

    return normalized.strip()