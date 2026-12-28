
import cv2
import mediapipe as mp
import time
from pathlib import Path

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

model_path = Path(__file__).with_name("hand_landmarker.task")

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=str(model_path)),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1
)

cap = cv2.VideoCapture(0)

def finger_up(tip, pip, landmarks):
    return landmarks[tip].y < landmarks[pip].y


def recognize_gesture(hand):

    index = finger_up(8, 6, hand)
    middle = finger_up(12, 10, hand)
    ring = finger_up(16, 14, hand)
    pinky = finger_up(20, 18, hand)

    # Check whether thumb is raised
    thumb = hand[4].y < hand[3].y - 0.02

    # THUMBS UP - check before FIST
    if thumb and not index and not middle and not ring and not pinky:
        return "THUMBS UP"

    # OPEN PALM
    if index and middle and ring and pinky:
        return "OPEN PALM"

    # FIST
    if not index and not middle and not ring and not pinky:
        return "FIST"

    # POINTING
    if index and not middle and not ring and not pinky:
        return "POINTING"

    return "UNKNOWN"


try:
    with HandLandmarker.create_from_options(options) as landmarker:
        while cap.isOpened():
            success, frame = cap.read()

            if not success:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            timestamp = time.monotonic_ns() // 1_000_000
            result = landmarker.detect_for_video(mp_image, timestamp)

            if result.hand_landmarks:
                for hand in result.hand_landmarks:
                    gesture = recognize_gesture(hand)

                    cv2.putText(
                        frame,
                        gesture,
                        (30, 60),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.5,
                        (0, 255, 0),
                        3
                    )

                    h, w, _ = frame.shape

                    for landmark in hand:
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)

            cv2.imshow("Gesture Recognition", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

finally:
    cap.release()
    cv2.destroyAllWindows()
