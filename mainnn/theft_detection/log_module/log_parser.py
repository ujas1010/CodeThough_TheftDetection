import pandas as pd
from datetime import datetime

class LogParser:
    def __init__(self, file_path="data/pos_logs.csv"):
        """
        Loads the POS logs from the CSV file.
        """
        try:
            # Try to read the CSV file
            self.logs = pd.read_csv(file_path)
            
            # Convert the 'timestamp' column from text to actual Time objects
            # This makes comparing times much easier and less error-prone
            self.logs['timestamp'] = pd.to_datetime(
                self.logs['timestamp'], 
                format="%H:%M:%S", 
                errors='coerce' # If a time is invalid, turn it to NaT (Not a Time)
            ).dt.time
            
            # Remove any rows where the time conversion failed
            self.logs = self.logs.dropna(subset=['timestamp'])
            
        except FileNotFoundError:
            print(f"⚠️ WARNING: Log file not found at {file_path}. Creating empty log.")
            # Create an empty dataframe with the correct columns so the app doesn't crash
            self.logs = pd.DataFrame(columns=['timestamp', 'event'])
        except Exception as e:
            print(f"⚠️ ERROR reading logs: {e}")
            self.logs = pd.DataFrame(columns=['timestamp', 'event'])

    def get_logs(self):
        """
        Returns the logs dataframe.
        """
        return self.logs