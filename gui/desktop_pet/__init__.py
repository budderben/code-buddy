"""
Desktop Pet GUI package containing physics, renderer, speech bubble, and window controller.
"""
from .pet_window import DesktopPetWindow
from .pet_renderer import PetRenderer
from .speech_bubble import SpeechBubble

__all__ = ["DesktopPetWindow", "PetRenderer", "SpeechBubble"]
