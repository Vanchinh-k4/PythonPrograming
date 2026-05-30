from flask import Flask, Response
import cv2
import mediapipe as mp
import paho.mqtt.client as mqtt
import time

# =========================
# FLASK
# =========================
app = Flask(__name__)

# =========================
# MQTT
# =========================
BROKER = "localhost"
TOPIC = "esp32/control"

client = mqtt.Client()
client.connect(BROKER, 1883, 60)

# =========================
# MEDIAPIPE
# =========================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7
)

# =========================
# CAMERA
# =========================
cap = cv2.VideoCapture(0)

last_command = ""

# =========================
# COUNT FINGERS
# =========================
def count_fingers(hand_landmarks):

    fingers = []

    tip_ids = [4, 8, 12, 16, 20]

    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    for tip in tip_ids[1:]:

        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers.count(1)

# =========================
# VIDEO STREAM
# =========================
def generate_frames():

    global last_command

    while True:

        success, frame = cap.read()

        if not success:
            continue

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        result = hands.process(rgb)

        command = ""

        if result.multi_hand_landmarks:

            for hand_landmarks in result.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                finger_count = count_fingers(hand_landmarks)

                # =====================
                # GESTURE CONTROL
                # =====================
                if finger_count == 1:
                    command = "LED1_ON"

                elif finger_count == 2:
                    command = "LED2_ON"

                elif finger_count == 3:
                    command = "LED3_ON"

                elif finger_count == 5:
                    command = "FAN_ON"

                elif finger_count == 0:
                    command = "ALL_OFF"

                # =====================
                # SEND MQTT
                # =====================
                if command != "" and command != last_command:

                    print("SEND:", command)

                    client.publish(TOPIC, command)

                    last_command = command

                    time.sleep(1)

                # =====================
                # DISPLAY INFO
                # =====================
                cv2.putText(
                    frame,
                    f'Fingers: {finger_count}',
                    (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,0),
                    2
                )

                cv2.putText(
                    frame,
                    f'Command: {command}',
                    (10, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,255),
                    2
                )

        # Encode frame
        ret, buffer = cv2.imencode('.jpg', frame)

        frame = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame +
            b'\r\n'
        )

# =========================
# WEB ROUTE
# =========================
@app.route('/')

def index():

    return """
    <html>
    <head>
        <title>AI Gesture Control</title>
    </head>
    <body>
        <h1>ESP32 AI Gesture System</h1>
        <img src="/video">
    </body>
    </html>
    """

# =========================
# VIDEO ROUTE
# =========================
@app.route('/video')

def video():

    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

# =========================
# MAIN
# =========================
if __name__ == "__main__":

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False
    )