from flask import Flask, Response, render_template
from picamera2 import Picamera2
import cv2
import logging


# Some good debugging
# logging.basicConfig(level=logging.DEBUG)

# Note: The picamera2 library only applies for the raspberry pi linux distros such as debian(bookworm) and what not.
# You might need to figure out another way to access your camera if you are running this on windows or mac. Sorry boo...

app = Flask(__name__)

try:
    picam2 = Picamera2()
    print("Starting up the camera...")
    picam2.configure(picam2.create_video_configuration(
        main={"format": "RGB888", "size": (1280, 720)}))
    picam2.start()
    print("Camera started successfully")
    picam2.set_controls({
        "AwbMode": 0,
        "ColourGains": (0.9, 2.3)
    })
    gains = picam2.capture_metadata()["ColourGains"]
    print("AWB Gains: ", gains)
except Exception as e:
    print("Unable to start camera", e)


def generate_frames():
    while True:
        frame = picam2.capture_array()
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route('/')
def video_feed():
    logging.info("Request video feed BB")
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/')
def index():
    return "Camera Stream Running. Access feed via /video_feed"


if __name__ == '__main__':
    print("Starting Camera Server...")
    app.run(host='0.0.0.0', port=5000, debug=False)
    print('Server started successfully')
