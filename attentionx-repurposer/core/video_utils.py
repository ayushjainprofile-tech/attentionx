from moviepy.editor import VideoFileClip
from core.audio_analysis import find_emotional_peaks
from core.face_tracking import get_face_center, compute_crop_x
from core.captioning import transcribe_audio, add_captions
import os
import uuid

def process_video_to_shorts(input_path, output_dir="output", window_sec=15):
    """
    Main orchestration function to turn a long video into short clips.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    generated_files = []
    
    clip = VideoFileClip(input_path)
    audio_path = f"temp_audio_{uuid.uuid4().hex[:6]}.wav"
    
    try:
        clip.audio.write_audiofile(audio_path, logger=None)
        
        # Step 1: Find Peaks
        peaks = find_emotional_peaks(audio_path, top_n=2, window_duration=window_sec)
        
        if not peaks:
            # Fallback
            peaks = [0]
            
        for idx, start_time in enumerate(peaks):
            end_time = min(start_time + window_sec, clip.duration)
            subclip = clip.subclip(start_time, end_time)
            
            # Step 2: Smart Crop
            # We sample the first frame of the subclip to find the face center
            first_frame = subclip.get_frame(0)
            center_x_norm, _ = get_face_center(first_frame)
            
            # Use MoviePy crop
            crop_x1, crop_x2 = compute_crop_x(clip.w, clip.h, center_x_norm)
            cropped_clip = subclip.crop(x1=crop_x1, y1=0, x2=crop_x2, y2=clip.h)
            
            # Resize gracefully to 1080x1920 to emulate short standard
            # Vertical videos usually have 9:16 AR
            cropped_clip = cropped_clip.resize(height=1920)
            
            # Step 3: Extract short audio segment context for transcription
            temp_snippet = f"temp_snippet_{idx}.wav"
            cropped_clip.audio.write_audiofile(temp_snippet, logger=None)
            
            transcript = transcribe_audio(temp_snippet)
            if os.path.exists(temp_snippet):
                os.remove(temp_snippet)
                
            # Step 4: Add Captions
            final_clip = add_captions(cropped_clip, transcript)
            
            out_file = os.path.join(output_dir, f"viral_short_{idx}_{uuid.uuid4().hex[:4]}.mp4")
            
            # Write out file
            final_clip.write_videofile(out_file, codec="libx264", audio_codec="aac", fps=24, logger=None)
            generated_files.append(out_file)
            
    finally:
        clip.close()
        if os.path.exists(audio_path):
            os.remove(audio_path)
            
    return generated_files
