import os
import cv2
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from database.models import Alert, engine, init_db
from sqlalchemy.orm import sessionmaker

# Configuration
app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
RESULT_FOLDER = 'static/results'
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULT_FOLDER'] = RESULT_FOLDER

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

Session = sessionmaker(bind=engine)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    session = Session()
    alerts = session.query(Alert).order_by(Alert.id.desc()).all()
    session.close()
    return render_template('upload.html', alerts=alerts)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'video' not in request.files:
        return redirect(request.url)
    
    file = request.files['video']
    
    if file.filename == '':
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save the uploaded file
        file.save(input_path)
        
        # Define output path (the analyzed video)
        output_filename = "analyzed_" + filename
        output_path = os.path.join(app.config['RESULT_FOLDER'], output_filename)
        
        # --- RUN THE DETECTION ENGINE ---
        # We import the processor function here (created in next step)
        from process_video import analyze_video
        analyze_video(input_path, output_path)
        
        # Redirect to result page (or home with result video)
        return redirect(url_for('index', result_video=output_filename))
    
    return redirect(url_for('index'))

if __name__ == "__main__":
    init_db() # Make sure DB is ready
    print("🚀 Server Running at: http://127.0.0.1:5000")
    app.run(debug=True, port=5000)