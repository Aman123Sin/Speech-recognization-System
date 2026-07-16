"""
audio_utils.py
----------------
Helper functions for microphone discovery and recognizer configuration.
"""

import speech_recognition as sr


def list_microphones() -> list:
    """Return a list of available microphone device names."""
    return sr.Microphone.list_microphone_names()


def get_recognizer(
    energy_threshold: int = 300,
    pause_threshold: float = 0.8,
    dynamic_energy: bool = True,
) -> sr.Recognizer:
    """
    Create and configure a speech_recognition.Recognizer instance.

    Parameters
    ----------
    energy_threshold : int
        Minimum audio energy to consider for recording (auto-adjusted
        by adjust_for_ambient_noise, but this is the starting point).
    pause_threshold : float
        Seconds of silence before a phrase is considered complete.
    dynamic_energy : bool
        Whether the recognizer should continuously adjust the energy
        threshold based on ambient noise.
    """
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = energy_threshold
    recognizer.pause_threshold = pause_threshold
    recognizer.dynamic_energy_threshold = dynamic_energy
    return recognizer


def transcribe_file(file_path: str, language: str = "en-US") -> str:
    """
    Transcribe an existing audio file (WAV/AIFF/FLAC) to text.
    Useful for batch processing instead of live microphone input.
    """
    recognizer = get_recognizer()
    with sr.AudioFile(file_path) as source:
        audio = recognizer.record(source)
    return recognizer.recognize_google(audio, language=language)
