"""
AI model integration for detecting intimate activity in images.
Uses CLIP zero-shot classification to detect kissing, romantic scenes, etc.
"""

import torch
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import logging
import numpy as np

logger = logging.getLogger(__name__)


class IntimateActivityDetector:
    """Detector for intimate activities using CLIP zero-shot classification."""
    
    def __init__(self, model_name: str = "openai/clip-vit-base-patch32", threshold: float = 0.25):
        """
        Initialize the detector with a CLIP model.
        
        Args:
            model_name: Hugging Face model identifier for CLIP
            threshold: Confidence threshold for detection (0.0-1.0)
        """
        self.threshold = threshold
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        try:
            self.model = CLIPModel.from_pretrained(model_name).to(self.device)
            self.processor = CLIPProcessor.from_pretrained(model_name)
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
        
        # Positive prompts for intimate scenes
        self.intimate_prompts = [
            "two people kissing",
            "romantic scene with couple",
            "intimate moment between people",
            "people in close physical contact",
            "couple embracing romantically",
            "people kissing passionately",
            "romantic embrace",
            "intimate romantic scene"
        ]
        
        # Negative prompts to reduce false positives
        self.negative_prompts = [
            "normal scene",
            "people talking",
            "people standing apart",
            "casual conversation",
            "professional setting",
            "people working"
        ]
    
    def detect_intimate_activity(self, image: Image.Image) -> tuple[bool, str]:
        """
        Detect if an image contains intimate activity.
        
        Args:
            image: PIL Image to analyze
            
        Returns:
            tuple: (is_intimate: bool, best_prompt: str) - Detection result and best matching prompt
        """
        try:
            # Prepare inputs
            inputs = self.processor(
                text=self.intimate_prompts + self.negative_prompts,
                images=image,
                return_tensors="pt",
                padding=True
            ).to(self.device)
            
            # Get model predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
            
            # Calculate similarity scores
            # logits_per_image shape: [1, num_prompts]
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1)
            
            # Get probabilities for intimate prompts (first len(intimate_prompts) items)
            intimate_probs = probs[0, :len(self.intimate_prompts)]
            negative_probs = probs[0, len(self.intimate_prompts):]
            
            # Get max probability for intimate scenes
            max_intimate_prob = intimate_probs.max().item()
            max_negative_prob = negative_probs.max().item()
            
            # Find which prompt had the highest score
            max_intimate_idx = intimate_probs.argmax().item()
            best_intimate_prompt = self.intimate_prompts[max_intimate_idx]
            
            # Check if intimate probability exceeds threshold and is higher than negative
            is_intimate = max_intimate_prob >= self.threshold and max_intimate_prob > max_negative_prob
            
            return (is_intimate, best_intimate_prompt)
            
        except Exception as e:
            logger.error(f"Error during detection: {e}", exc_info=True)
            # Return False on error to avoid false positives
            return (False, "error")


# Global detector instance (lazy loaded)
_detector = None


def get_detector(model_name: str = "openai/clip-vit-base-patch32", threshold: float = 0.25) -> IntimateActivityDetector:
    """
    Get or create the global detector instance.
    
    Args:
        model_name: Hugging Face model identifier
        threshold: Confidence threshold for detection
        
    Returns:
        IntimateActivityDetector: The detector instance
    """
    global _detector
    if _detector is None:
        _detector = IntimateActivityDetector(model_name=model_name, threshold=threshold)
    return _detector


def detect_intimate_activity(image: Image.Image, model_name: str = "openai/clip-vit-base-patch32", threshold: float = 0.25) -> tuple[bool, str]:
    """
    Convenience function to detect intimate activity in an image.
    
    Args:
        image: PIL Image to analyze
        model_name: Hugging Face model identifier (only used on first call)
        threshold: Confidence threshold for detection (only used on first call)
        
    Returns:
        tuple: (is_intimate: bool, best_prompt: str) - Detection result and best matching prompt
    """
    detector = get_detector(model_name=model_name, threshold=threshold)
    return detector.detect_intimate_activity(image)
