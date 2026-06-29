from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from datetime import datetime

Base = declarative_base()

# 1. Define the Table Structure
class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True)
    timestamp = Column(String)       # The time in the video when theft happened
    alert_type = Column(String)      # e.g., "Unauthorized Access"
    snapshot_path = Column(String)   # Link to the saved image

# 2. Setup the Database Connection (SQLite file)
engine = create_engine('sqlite:///theft_data.db', echo=False)

# 3. Function to initialize DB (create tables)
def init_db():
    Base.metadata.create_all(engine)