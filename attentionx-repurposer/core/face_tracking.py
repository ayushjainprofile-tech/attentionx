import cv2
import mediapipe as mp

def get_face_center(frame):
    """
    Returns the normalized (x, y) center of the main face in the frame using MediaPipe.
    If no face is found, returns (0.5, 0.5) to keep crop centered.
    """
    mp_face_detection = mp.solutions.face_detection
    with mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5) as face_detection:
        # Convert BGR to RGB
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_detection.process(image_rgb)
        
        if not results.detections:
            return 0.5, 0.5
        
        # Get the first (most prominent) face
        detection = results.detections[0]
        bboxC = detection.location_data.relative_bounding_box
        
        x_center = bboxC.xmin + (bboxC.width / 2)
        y_center = bboxC.ymin + (bboxC.height / 2)
        
        return x_center, y_center

def compute_crop_x(video_width, video_height, center_x_normalized):
    """
    Computes the starting X pixel to crop for a 9:16 vertical video.
    """
    target_aspect_ratio = 9.0 / 16.0
    target_width = video_height * target_aspect_ratio
    
    center_x_px = center_x_normalized * video_width
    
    # Calculate crop start point
    crop_x1 = int(center_x_px - (target_width / 2))
    crop_x2 = int(center_x_px + (target_width / 2))
    
    # Keep within boundaries
    if crop_x1 < 0:
        crop_x2 -= crop_x1
        crop_x1 = 0
    if crop_x2 > video_width:
        crop_x1 -= (crop_x2 - video_width)
        crop_x2 = video_width
        crop_x1 = max(0, crop_x1)
        
    return crop_x1, crop_x2
