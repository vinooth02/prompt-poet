from typing import Dict, Any, List
import random


class RecommendAgent:
    """
    RecommendAgent generates the final poem text and suggested titles
    based on the poem_plan, user_profile, and emotion_info.

    In this implementation, it uses a lightweight rule-based generator
    instead of calling an external language model.
    """

    def generate_poems(
        self,
        poem_plan: Dict[str, Any],
        user_profile: Dict[str, Any],
        emotion_info: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Generate a main poem and a couple of variants.

        Returns:
          {
            "title": str,
            "poem": str,
            "style": str,
            "tone": str,
            "length": str,
            "variants": [
               {"title": str, "poem": str}, ...
            ]
          }
        """
        primary_emotion = emotion_info.get("primary_emotion", "neutral")
        tone = poem_plan.get("tone", "balanced and thoughtful")
        style = poem_plan.get("style", "free verse")
        length_pref = poem_plan.get("length_preference", "medium")
        line_count = poem_plan.get("line_count", 10)
        keywords = poem_plan.get("keywords", [])

        topic = user_profile.get("topic", "your inner world")
        recipient = user_profile.get("recipient", "you")
        desired_feel = user_profile.get("desired_feel", "neutral")

        # Main poem
        main_title = self._make_title(topic, primary_emotion, desired_feel)
        main_poem_lines = self._generate_lines(
            topic, recipient, tone, style, line_count, keywords, variant_seed=0
        )
        main_poem_text = "\n".join(main_poem_lines)

        # Create a couple of variants
        variants = []
        for seed in [1, 2]:
            v_title = self._make_title(topic, primary_emotion, desired_feel, seed)
            v_lines = self._generate_lines(
                topic, recipient, tone, style, line_count, keywords, variant_seed=seed
            )
            variants.append(
                {
                    "title": v_title,
                    "poem": "\n".join(v_lines),
                }
            )

        return {
            "title": main_title,
            "poem": main_poem_text,
            "style": style,
            "tone": tone,
            "length": length_pref,
            "variants": variants,
        }

    def _make_title(
        self,
        topic: str,
        emotion: str,
        desired_feel: str,
        seed: int = 0,
    ) -> str:
        topic_clean = topic.strip().capitalize() if topic else "Untitled Feelings"
        pieces = {
            "happy": ["Glow", "Sunrise", "Bright Echoes"],
            "sad": ["Soft Rain", "Quiet Nights", "Gentle Wounds"],
            "angry": ["Storm", "Fire Inside", "Unbroken Flame"],
            "surprised": ["Spark", "Sudden Light", "Unexpected Skies"],
            "neutral": ["Stillness", "Shades", "In-Between"],
        }

        emotion_list = pieces.get(emotion, pieces["neutral"])
        idx = seed % len(emotion_list)
        suffix = emotion_list[idx]

        feel_word = desired_feel.strip().capitalize() if desired_feel else "Feelings"
        return f"{topic_clean} of {suffix} ({feel_word})"

    def _generate_lines(
        self,
        topic: str,
        recipient: str,
        tone: str,
        style: str,
        line_count: int,
        keywords: List[str],
        variant_seed: int = 0,
    ) -> List[str]:
        """
        Rule-based line generator. Uses topic, tone, style, and keywords
        to assemble a poem. The 'variant_seed' changes phrasing.
        """
        random.seed(variant_seed + line_count)

        if not keywords:
            keywords = ["feelings", "memories"]

        # Base templates; we will slightly vary them with keywords/topic
        base_openers = [
            f"To {recipient}, where {topic} quietly lives,",
            f"In the space of {topic}, {recipient} gently breathes,",
            f"Between each thought of {topic}, I find you, {recipient},",
            f"Under the sky of {topic}, your name drifts softly,",
        ]

        mid_templates = [
            "Every {kw} becomes a lantern in the dark,",
            "I trace {kw} like constellations across my mind,",
            "The silence between us hums with {kw},",
            "I place my {kw} in the pocket of this night,",
        ]

        closer_templates = [
            "And in this moment, I let the heart speak softly.",
            "So may these lines hold you when the world feels loud.",
            "This is how I say the things I never learned to say aloud.",
            "Let this small poem rest beside your breathing.",
        ]

        # Modify closers slightly based on tone/style
        if "uplift" in tone or "joyful" in tone:
            closer_templates.append("May this lightness find you exactly where you are.")
        if "tender" in tone or "compassionate" in tone:
            closer_templates.append("If it hurts tonight, let these words sit beside your tears.")

        lines: List[str] = []

        # Choose an opening
        opener = base_openers[variant_seed % len(base_openers)]
        lines.append(opener)

        # A line hinting tone and style
        lines.append(f"{style.title()} and {tone}, these words begin to rise.")

        # Middle section with keywords
        middle_lines_count = max(2, line_count - 4)
        for i in range(middle_lines_count):
            kw = keywords[i % len(keywords)]
            template = mid_templates[(variant_seed + i) % len(mid_templates)]
            lines.append(template.format(kw=kw))

        # Two closing lines
        for i in range(2):
            lines.append(closer_templates[(variant_seed + i) % len(closer_templates)])

        # If we still need more lines (for long poems), repeat a soft motif
        while len(lines) < line_count:
            lines.append(f"And still, {topic} and {recipient} circle each other in quiet orbit.")

        return lines[:line_count]