from typing import Dict, Any, Optional


class DetectionAgent:
    """
    DetectionAgent is responsible for handling and normalizing emotion data.

    In this app, the actual emotion detection is done in the browser using the webcam
    (or an uploaded image) and a simple heuristic based on brightness and colour.
    The frontend sends an emotion label (e.g. "happy", "sad", "angry", "crying",
    "surprised", "neutral") plus a confidence value.

    DetectionAgent's job is to:
      - Validate the label.
      - Map unknown labels to 'neutral'.
      - Clamp and store a confidence score.
    """

    VALID_EMOTIONS = ["happy", "sad", "angry", "crying", "surprised", "neutral"]

    def process_emotion(self, label: Optional[str], confidence: float) -> Dict[str, Any]:
        """
        Normalize the received emotion label and confidence.

        :param label: Emotion label from frontend (may be None or unknown).
        :param confidence: Confidence score between 0 and 1 (approximate).
        :return: emotion_info dict with:
                 - primary_emotion: normalized emotion label
                 - confidence: float in [0, 1]
                 - is_confident: bool (True if confidence >= 0.6)
        """
        if not label:
            normalized_label = "neutral"
        else:
            label = label.lower().strip()
            if label not in self.VALID_EMOTIONS:
                normalized_label = "neutral"
            else:
                normalized_label = label

        # Clamp confidence between 0 and 1
        try:
            confidence_val = float(confidence)
        except (TypeError, ValueError):
            confidence_val = 0.0

        confidence_val = max(0.0, min(1.0, confidence_val))
        is_confident = confidence_val >= 0.6

        return {
            "primary_emotion": normalized_label,
            "confidence": confidence_val,
            "is_confident": is_confident,
        }
