from typing import Dict, Any


class ListenAgent:
    """
    ListenAgent collects and structures user answers from the questionnaire.
    It does not perform any emotion detection; it only understands
    what the user wants in terms of topic, audience, mood, and length.
    """

    def process_answers(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert raw JSON payload into a structured user_profile dict.

        Expected keys in `data`:
          - topic: str
          - recipient: str
          - desired_feel: str
          - length: str (short|medium|long)
          - extra_notes: str (optional)
        """
        topic = (data.get("topic") or "").strip()
        recipient = (data.get("recipient") or "").strip()
        desired_feel = (data.get("desired_feel") or "").strip().lower()
        length = (data.get("length") or "").strip().lower()
        extra_notes = (data.get("extra_notes") or "").strip()

        # Apply some simple defaults
        if not length:
            length = "medium"

        if not desired_feel:
            desired_feel = "neutral"

        user_profile = {
            "topic": topic if topic else "your inner world",
            "recipient": recipient if recipient else "you",
            "desired_feel": desired_feel,
            "length_preference": length,
            "extra_notes": extra_notes,
        }

        return user_profile