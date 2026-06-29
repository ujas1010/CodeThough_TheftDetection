import cv2
import os
from datetime import datetime, timedelta
from vision.detector import Detector
from logic.rule_engine import RuleEngine

def analyze_video(input_path, output_path):
    print(f"🔍 Analyzing {input_path}...")
    
    # 1. Initialize Systems
    detector = Detector()
    engine = RuleEngine()
    
    # 2. Open Video
    cap = cv2.VideoCapture(input_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(cap.get(3))
    height = int(cap.get(4))
    
    # 3. Setup Video Writer (Saves the result)
    # 'avc1' is usually best for browser, 'mp4v' is safe for VLC
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') 
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    frame_count = 0
    
    # Assume video starts at 00:00:00
    start_time = datetime.strptime("00:00:00", "%H:%M:%S")

    print("Processing... Press Ctrl+C to stop.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # --- A. Calculate Video Time ---
    # ... inside the while loop in process_uploaded_video.py ...

        # --- A. Calculate Video Time ---
        current_video_time = start_time + timedelta(seconds=frame_count/fps)
        
        # --- B. Run AI Detection ---
        # Now expecting 4 return values
        is_drawer_open, is_person, is_concealing, vis_frame = detector.detect_drawer(frame)

        # --- C. LOGIC: UNAUTHORIZED DRAWER ---
        if is_drawer_open:
            is_unauthorized = engine.check_event(True, vis_frame, current_video_time)
            
            if is_unauthorized:
                # Visual Alert
                cv2.rectangle(vis_frame, (50, 50), (width-50, 120), (0, 0, 255), -1)
                cv2.putText(vis_frame, "⚠️ UNAUTHORIZED ACCESS", (80, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
            else:
                cv2.putText(vis_frame, "✅ Drawer Authorized", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # --- D. LOGIC: MONEY THEFT / CONCEALMENT ---
        if is_drawer_open and is_concealing:
            # BIG RED ALERT
            cv2.rectangle(vis_frame, (0, height-100), (width, height), (0, 0, 255), -1)
            
            # Explicitly state the logic
            alert_text = "MONEY THEFT: CONCEALMENT DETECTED"
            cv2.putText(vis_frame, alert_text, (50, height-50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
            
            # Save this alert
            engine.save_theft_alert(vis_frame, current_video_time)
        
        # Alert if suspicious item is seen even if drawer is closed (Suspicious preparation)
        elif is_concealing:
             cv2.putText(vis_frame, "⚠️ SUSPICIOUS ITEM DETECTED", (50, height-50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

        # --- E. LOGIC: UNATTENDED ---
        if is_drawer_open and not is_person:
            cv2.putText(vis_frame, "⚠️ UNATTENDED", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

        # --- F. Save Frame ---
        out.write(vis_frame)
        
        frame_count += 1
        if frame_count % 30 == 0:
            print(f"Processing: {current_video_time.strftime('%H:%M:%S')}")