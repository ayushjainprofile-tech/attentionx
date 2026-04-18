import librosa
import numpy as np

def find_emotional_peaks(audio_path, top_n=3, window_duration=15, min_distance=15):
    """
    Finds the highest energy (loudest) peaks in the audio which correlate with
    emotional/excitement peaks.
    
    Args:
        audio_path (str): path to the extracted audio file.
        top_n (int): top N peaks to return.
        window_duration (int): duration in seconds for each peak context (e.g. crop snippet length).
        min_distance (int): minimum distance in seconds between peaks to avoid overlapping snippets.
        
    Returns:
        List of start times (in seconds) for the viral moments.
    """
    try:
        y, sr = librosa.load(audio_path, sr=None)
    except Exception as e:
        print(f"Error loading audio: {e}")
        return []

    # Calculate short-time energy (RMS)
    rms = librosa.feature.rms(y=y)[0]
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
    
    # Smooth the energy curve using a moving average
    kernel_size = int(sr / 512) # roughly 1 second window
    if kernel_size == 0: kernel_size = 1
    kernel = np.ones(kernel_size) / kernel_size
    smoothed_rms = np.convolve(rms, kernel, mode='same')
    
    # Find peaks
    peaks = []
    sorted_indices = np.argsort(smoothed_rms)[::-1]
    
    for idx in sorted_indices:
        time_sec = times[idx]
        
        # Check distance constraint against existing peaks
        if all(abs(time_sec - p) >= min_distance for p in peaks):
            # Try to place peak in the middle of our window, or at least positive start
            start_time = max(0, time_sec - (window_duration * 0.2)) 
            peaks.append(start_time)
            
        if len(peaks) >= top_n:
            break
            
    return sorted(peaks)
