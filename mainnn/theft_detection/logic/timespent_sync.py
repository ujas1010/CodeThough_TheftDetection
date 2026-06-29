from datetime import datetime, timedelta
import pandas as pd

# Configuration: How many seconds is a log valid? (e.g., 2 seconds)
TIME_WINDOW = 2 

class TimestampSync:
    def __init__(self, log_file="data/pos_logs.csv"):
        # Load logs ONCE when starting
        try:
            self.logs = pd.read_csv(log_file)
            self.logs['timestamp'] = pd.to_datetime(self.logs['timestamp'], format="%H:%M:%S").dt.time
        except:
            self.logs = []

    def is_authorized(self, current_video_time):
        """
        Args: current_video_time (datetime object)
        Returns: True if authorized, False if theft
        """
        check_time = current_video_time.time()
        
        for log_time in self.logs['timestamp']:
            # Calculate difference in seconds
            dummy_date = datetime(2000, 1, 1)
            dt_check = datetime.combine(dummy_date, check_time)
            dt_log = datetime.combine(dummy_date, log_time)
            
            diff = abs((dt_check - dt_log).total_seconds())
            
            if diff <= TIME_WINDOW:
                return True # Found a matching log, it's safe
        
        return False # No log found, it's suspicious!