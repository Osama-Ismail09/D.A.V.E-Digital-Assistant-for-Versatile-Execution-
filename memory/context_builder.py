from memory.models import Message


class ConversationContextBuilder:
    def build(
        self,
        messages: list[Message],
        current_prompt: str,
    ) -> str:
        lines: list[str] = []

        for message in messages:
            role = message.role.value.upper()

            lines.append(
                f"{role}: {message.content}"
            )

        lines.append(
            f"USER: {current_prompt}"
        )

        lines.append(
            "ASSISTANT:"
        )

        return "\n".join(lines)