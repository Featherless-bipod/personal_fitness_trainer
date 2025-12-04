from flask import Flask, render_template, Response, request, redirect, url_for
import cv2
import os
from models.pose_detector import PoseDetector
from services.squat_analyzer import SquatAnalyzerRefined
import numpy as np

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global variables for webcam stream
camera = cv2.VideoCapture(0)
pose_detector = PoseDetector()
squat_analyzer = SquatAnalyzerRefined()

def gen_frames():
    global camera, pose_detector, squat_analyzer
    while True:
        success, frame = camera.read()
        if not success:
            break
        else:
            # Process frame
            landmarks = pose_detector.process_frame(frame)
            analysis = squat_analyzer.update(landmarks)
            
            # Draw annotations
            if landmarks:
                mp_drawing = __import__('mediapipe').solutions.drawing_utils
                mp_pose = __import__('mediapipe').solutions.pose
                mp_drawing.draw_landmarks(
                    frame, landmarks, mp_pose.POSE_CONNECTIONS)
                
            # Overlay stats
            cv2.putText(frame, f"Reps: {analysis['counter']}", (10, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
            cv2.putText(frame, f"Stage: {analysis['stage']}", (10, 100), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
            cv2.putText(frame, f"Feedback: {analysis['feedback']}", (10, 150), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2, cv2.LINE_AA)
            
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'file' not in request.files:
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        return redirect(request.url)
    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        # For now, just redirect back. 
        # In a real app, we'd process the uploaded video similar to webcam.
        return "Video uploaded successfully (processing not implemented in this demo)"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
