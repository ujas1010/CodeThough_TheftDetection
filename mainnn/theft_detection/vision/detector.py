import cv2
import numpy as np
from ultralytics import YOLO

class Detector:
    def __init__(self):
        print("Loading AI (YOLO) and Motion Detector...")
        
        # 1. Load YOLO for People/Phones
        self.model = YOLO('yolov8n.pt')
        self.PERSON_CLASS_ID = 0
        self.PHONE_CLASS_ID = 67
        
        # 2. Motion Settings
        self.motion_threshold = 500
        self.roi = (50, 50, 200, 200) 
        
        # 3. --- ADD THIS MISSING LINE ---
        self.prev_frame = None
        # ------------------------------
    def detect_drawer(self, frame):
        """
        Returns:
           is_drawer_open (bool): Motion in ROI
           is_person (bool): YOLO Person
           is_concealing (bool): YOLO Bag/Phone (Theft Indicator)
           annotated_frame (image): Visuals
        """
        
        annotated_frame = frame.copy()
        
        # --- 1. YOLO DETECTION ---
        is_person = False
        is_concealing = False 
        
        results = self.model(frame, verbose=False)
        
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                confidence = float(box.conf[0])
                
                # --- LOWER THRESHOLD ---
                # Changed from 0.5 to 0.3 to catch blurry bags/phones
                if confidence > 0.2: 
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    label = self.model.names[cls_id]
                    color = (0, 255, 0) 
                    
                    # --- DEFINE "THEFT TOOLS" ---
                    # 26=Handbag, 27=Backpack, 67=Cell Phone, 31=Suitcase, 32=Frisbee(looks like wallet), 73=Book
                    if cls_id in [26, 27, 67, 31, 73]: 
                        is_concealing = True
                        color = (0, 0, 255) # Red
                        label = f"THEFT TOOL: {label.upper()}"
                    
                    # Draw the box
                    cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(annotated_frame, f"{label}", (x1, y1 - 10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

                    if cls_id == 0: is_person = True # Class 0 is always Person

        # --- 2. MOTION DETECTION (ROI) ---
        x, y, w, h = self.roi
        drawer_area = frame[y:y+h, x:x+w]
        cv2.rectangle(annotated_frame, (x, y), (x+w, y+h), (255, 255, 0), 2) # Yellow Box
        
        is_drawer_open = False
        if drawer_area.size > 0:
            gray = cv2.cvtColor(drawer_area, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)
            
            if self.prev_frame is None:
                self.prev_frame = gray
            else:
                delta = cv2.absdiff(self.prev_frame, gray)
                thresh = cv2.threshold(delta, 25, 255, cv2.THRESH_BINARY)[1]
                motion_score = cv2.countNonZero(thresh)
                self.prev_frame = gray
                if motion_score > self.motion_threshold:
                    is_drawer_open = True

        return is_drawer_open, is_person, is_concealing, annotated_frame