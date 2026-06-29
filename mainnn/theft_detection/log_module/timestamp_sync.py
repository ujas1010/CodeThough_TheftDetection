from datetime import datetime, time, timedelta
from log_module.log_parser import LogParser

class TimestampSync:
    def __init__(self):
        self.parser = LogParser()
        # Time Window: If a log is within 2 seconds of the video time, it's authorized.
        self.TIME_WINDOW = 2 

    def is_authorized(self, video_time):
        """
        Checks if the current video time matches a log entry.
        """
        logs = self.parser.get_logs()
        
        # 1. Convert the input 'video_time' to a standard 'time' object
        check_time = None
        
        if isinstance(video_time, datetime):
            # If it's a full datetime (e.g. 1900-01-01 14:30:00), extract just the time
            check_time = video_time.time()
        elif isinstance(video_time, time):
            # If it's already a time object, use it
            check_time = video_time
        elif isinstance(video_time, str):
            # If it's a string, parse it
            try:
                check_time = datetime.strptime(video_time, "%H:%M:%S").time()
            except:
                return False
        
        if check_time is None:
            return False

        # 2. Compare with logs
        # We use a dummy date (2000-01-01) to allow math subtraction on time objects
        dummy_date = datetime(2000, 1, 1)
        dt_check = datetime.combine(dummy_date, check_time)

        for log_time in logs['timestamp']:
            dt_log = datetime.combine(dummy_date, log_time)
            
            # Calculate difference in seconds
            diff_seconds = abs((dt_check - dt_log).total_seconds())
            
            if diff_seconds <= self.TIME_WINDOW:
                return True # It's authorized!
                    
        return False # No matching log found -> Theft!