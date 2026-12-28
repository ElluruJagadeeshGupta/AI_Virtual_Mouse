
import cv2
import mediapipe as mp
import time
from pathlib import Path

# Load MediaPipe Hand Landmarker
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

model_path = Path(__file__).with_name("hand_landmarker.task")

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=str(model_path)),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=2
)

connections = [
    (0,1), (1,2), (2,3), (3,4),
    (0,5), (5,6), (6,7), (7,8),
    (5,9), (9,10), (10,11), (11,12),
    (9,13), (13,14), (14,15), (15,16),
    (13,17), (17,18), (18,19), (19,20),
    (0,17)
]

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open webcam!")
    exit()

print("Hand detection started. Press Q to stop.")

try:
    with HandLandmarker.create_from_options(options) as landmarker:

        while cap.isOpened():
            success, frame = cap.read()

            if not success:
                print("Failed to capture frame")
                break

            frame = cv2.flip(frame, 1)

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            timestamp = time.monotonic_ns() // 1_000_000

            result = landmarker.detect_for_video(
                mp_image, timestamp
            )

            if result.hand_landmarks:

                for hand in result.hand_landmarks:

                    h, w, _ = frame.shape
                    points = []

                    for landmark in hand:
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        points.append((x, y))

                    # Draw connections
                    for start, end in connections:
                        cv2.line(
                            frame,
                            points[start],
                            points[end],
                            (0, 255, 0),
                            2
                        )

                    # Draw 21 landmarks
                    for point in points:
                        cv2.circle(
                            frame,
                            point,
                            5,
                            (0, 0, 255),
                            -1
                        )

                cv2.putText(
                    frame,
                    f"Hands Detected: {len(result.hand_landmarks)}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 0, 0),
                    2
                )

            cv2.imshow("AI Hand Detection", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

finally:
    cap.release()
    cv2.destroyAllWindows()
    print("Webcam stopped.")
