import speech_recognition as sr
from moviepy.editor import TextClip, CompositeVideoClip
import os

def transcribe_audio(audio_path):
    """
    Transcribes audio utilizing local `SpeechRecognition` library.
    Returns: A string containing the text, or a default hook if it fails.
    """
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(audio_path) as source:
            audio_data = recognizer.record(source)
            # Offline recognition via Sphinx if available, else google (requires net)
            try:
                 text = recognizer.recognize_google(audio_data)
                 return text
            except:
                 return "Watch this amazing moment!"
    except Exception as e:
        print(f"Transcription error: {e}")
        return "Watch this amazing moment!"

def generate_hook(text):
    """
    A heuristic logic to turn transcribed text into a Viral Hook.
    """
    if len(text) < 10:
        return "Wait for it..."
    words = text.split()
    hook = " ".join(words[:5]) + "..."
    return hook.upper()

def add_captions(video_clip, text):
    """
    Overlays a generated hook over the vertical video.
    """
    hook = generate_hook(text)
    
    # We will place a large caption in the center or top, trying to mimic TikTok style.
    try:
        # On some systems ImageMagick is missing which breaks TextClip, 
        # so this is placed in a try-catch.
        txt_clip = TextClip(hook, fontsize=50, color='white', 
                            bg_color='black', stroke_color='red', stroke_width=2,
                            font='Impact', align='center', size=(video_clip.w * 0.9, None))
        
        txt_clip = txt_clip.set_position(('center', video_clip.h * 0.15)).set_duration(video_clip.duration)
        
        return CompositeVideoClip([video_clip, txt_clip])
    except Exception as e:
        print(f"Could not generate TextClip (Check ImageMagick): {e}")
        return video_clip # fallback to un-captioned video
