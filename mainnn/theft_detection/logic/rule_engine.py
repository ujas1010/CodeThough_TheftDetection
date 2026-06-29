import cv2
import os
from datetime import datetime, timedelta
from database.models import Alert, engine
from sqlalchemy.orm import sessionmaker
from log_module.timestamp_sync import TimestampSync

Session = sessionmaker(bind=engine)

class RuleEngine:
    def __init__(self):
        self.sync = TimestampSync()
        self.session = Session()
        self.last_alert_time = None
        self.alert_cooldown = 10

    def check_event(self, is_drawer_open, frame, current_video_time):
        if is_drawer_open:
            authorized = self.sync.is_authorized(current_video_time)
            
            if not authorized:
                should_alert = False

                if self.last_alert_time is None:
                    should_alert = True
                else:
                    diff = (current_video_time - self.last_alert_time).total_seconds()
                    if diff > self.alert_cooldown:
                        should_alert = True
                
                if should_alert:
                    self.save_theft_alert(frame, current_video_time)
                    self.last_alert_time = current_video_time

    def save_theft_alert(self, frame, video_time):
        print(f"⚠️ SAVING ALERT to DB at {video_time.strftime('%H:%M:%S')}")
        
        # 1. Get the project root directory (go up two levels from this file)
        current_file_path = os.path.abspath(__file__)
        project_root = os.path.dirname(os.path.dirname(current_file_path))
        
        # 2. Define the snapshot directory
        snapshot_dir = os.path.join(project_root, "static", "snapshots")
        
        # 3. Create folder if it doesn't exist
        os.makedirs(snapshot_dir, exist_ok=True)
        
        # 4. Create the full file path
        timestamp_str = video_time.strftime("%H-%M-%S")
        filename = f"theft_{timestamp_str}.jpg"
        full_path = os.path.join(snapshot_dir, filename)
        
        # 5. Save the image file
        success = cv2.imwrite(full_path, frame)
        if not success:
            print(f"❌ ERROR: Could not save image to {full_path}")
        
        # 6. Prepare the path for the Database (Web-friendly path)
        # We need "static/snapshots/filename.jpg" not "C:\Users\..."
        web_path = os.path.join("static", "snapshots", filename).replace("\\", "/")
        
        # 7. Save to Database
        alert = Alert(
            timestamp=timestamp_str,
            alert_type="Unauthorized Drawer Open",
            snapshot_path=web_path
        )
        self.session.add(alert)
        self.session.commit()