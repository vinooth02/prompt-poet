from typing import Dict, Any


class SelectionAgent:
    """
    SelectionAgent combines the user_profile and emotion_info
    to decide how the poem should look and feel.

    It outputs a poem_plan dict that includes:
      - tone
      - style
      - line_count
      - keywords
    """

    def create_plan(self, user_profile: Dict[str, Any], emotion_info: Dict[str, Any]) -> Dict[str, Any]:
        desired_feel = user_profile.get("desired_feel", "neutral").lower()
        length_pref = user_profile.get("length_preference", "medium").lower()
        primary_emotion = emotion_info.get("primary_emotion", "neutral").lower()

        # Decide tone: combine desired feel and detected emotion
        tone = self._choose_tone(desired_feel, primary_emotion)

        # Decide style based on tone/emotion
        if primary_emotion == "happy":
            style = "rhyming"
        elif primary_emotion == "sad":
            style = "free verse"
        elif primary_emotion == "angry":
            style = "strong rhythm"
        elif primary_emotion == "surprised":
            style = "haiku-like"
        else:
            style = "gentle free verse"

        # Decide line count from length preference
        if length_pref == "short":
            line_count = 6
        elif length_pref == "long":
            line_count = 16
        else:
            line_count = 10

        # Extract keywords from topic and extra notes
        topic = user_profile.get("topic", "your inner world")
        extra_notes = user_profile.get("extra_notes", "")
        keywords = self._extract_keywords(topic, extra_notes)

        poem_plan = {
            "tone": tone,
            "style": style,
            "line_count": line_count,
            "keywords": keywords,
            "length_preference": length_pref,
        }

        return poem_plan

    def _choose_tone(self, desired_feel: str, emotion: str) -> str:
        """
        Very simple rule-based mapping from desired feel + detected emotion
        to an overall tone description.
        """
        if desired_feel in ["hopeful", "motivational", "inspiring"]:
            if emotion == "sad":
                return "gently encouraging and warm"
            return "bright and uplifting"

        if desired_feel in ["nostalgic", "reflective"]:
            return "soft, reflective and slightly nostalgic"

        if desired_feel in ["comforting", "calm", "relaxed"]:
            return "calming and reassuring"

        # Fallbacks based on emotion only
        if emotion == "happy":
            return "joyful and playful"
        if emotion == "sad":
            return "tender and compassionate"
        if emotion == "angry":
            return "bold and intense"
        if emotion == "surprised":
            return "curious and wonder-filled"

        return "balanced and thoughtful"

    def _extract_keywords(self, topic: str, extra_notes: str) -> list:
        """
        Super light 'keyword' extraction: split on spaces, keep a few
        non-trivial words, and combine with topic.
        """
        raw_text = f"{topic} {extra_notes}".strip()
        if not raw_text:
            return ["feelings", "memories"]

        words = [w.strip(".,!?;:").lower() for w in raw_text.split()]
        words = [w for w in words if len(w) > 3]

        # Keep up to 6 unique keywords
        unique = []
        for w in words:
            if w not in unique:
                unique.append(w)
            if len(unique) >= 6:
                break

        if not unique:
            unique = ["feelings", "memories"]

        return unique