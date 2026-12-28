
import cv2
import mediapipe as mp
import pyautogui
import time
import math
from pathlib import Path

# =====================================
# 1. SCREEN CONFIGURATION
# =====================================

screen_width, screen_height = pyautogui.size()

pyautogui.FAILSAFE = True

smoothening = 5

prev_x, prev_y = 0, 0
curr_x, curr_y = 0, 0

# Click control
pinch_active = False
right_click_active = False

# Scroll control
previous_scroll_y = None
scroll_amount = 0

SCROLL_THRESHOLD = 0.003
SCROLL_SENSITIVITY = 900

# Click debounce
last_click_time = 0
CLICK_DELAY = 0.5

# =====================================
# 2. MEDIAPIPE CONFIGURATION
# =====================================

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

model_path = Path(__file__).with_name("hand_landmarker.task")

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=str(model_path)
    ),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1
)

# =====================================
# 3. FINGER DETECTION FUNCTION
# =====================================

def is_up(hand, tip, pip):
    return hand[tip].y < hand[pip].y


# =====================================
# 4. START WEBCAM
# =====================================

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open webcam!")
    exit()

print("AI VIRTUAL MOUSE STARTED")
print("--------------------------------")
print("Index finger       : Move cursor")
print("Thumb + index pinch: Left click")
print("Two fingers up     : Scroll")
print("Closed fist        : Right click")
print("Press Q             : Exit")
print("--------------------------------")


# =====================================
# 5. MAIN PROGRAM
# =====================================

try:

    with HandLandmarker.create_from_options(options) as landmarker:

        while cap.isOpened():

            success, frame = cap.read()

            if not success:
                break

            frame = cv2.flip(frame, 1)

            h, w, _ = frame.shape

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            timestamp = time.monotonic_ns() // 1_000_000

            result = landmarker.detect_for_video(
                mp_image,
                timestamp
            )

            status = "HAND NOT DETECTED"

            # =====================================
            # 6. HAND LANDMARK PROCESSING
            # =====================================

            if result.hand_landmarks:

                hand = result.hand_landmarks[0]

                index_up = is_up(hand, 8, 6)
                middle_up = is_up(hand, 12, 10)
                ring_up = is_up(hand, 16, 14)
                pinky_up = is_up(hand, 20, 18)

                # Thumb and index distance
                pinch_distance = math.hypot(
                    hand[4].x - hand[8].x,
                    hand[4].y - hand[8].y
                )

                # =====================================
                # 7. GESTURE CLASSIFICATION
                # =====================================

                # Scroll: index and middle fingers up
                # and separated from each other
                finger_distance = math.hypot(
                    hand[8].x - hand[12].x,
                    hand[8].y - hand[12].y
                )

                scroll_pose = (
                    index_up
                    and middle_up
                    and not ring_up
                    and not pinky_up
                    and finger_distance > 0.08
                    and pinch_distance > 0.12
                )

                # Right click: closed fist
                fist_pose = (
                    not index_up
                    and not middle_up
                    and not ring_up
                    and not pinky_up
                    and pinch_distance > 0.06
                )

                # =====================================
                # 8. SCROLLING
                # =====================================

                if scroll_pose:

                    status = "SCROLL MODE"

                    current_y = (
                        hand[8].y + hand[12].y
                    ) / 2

                    if previous_scroll_y is not None:

                        delta = previous_scroll_y - current_y

                        if abs(delta) > SCROLL_THRESHOLD:

                            scroll_amount += (
                                delta * SCROLL_SENSITIVITY
                            )

                            steps = int(scroll_amount)

                            if steps != 0:

                                pyautogui.scroll(steps)

                                scroll_amount -= steps

                    previous_scroll_y = current_y

                    # Reset click states
                    pinch_active = False
                    right_click_active = False

                else:

                    previous_scroll_y = None
                    scroll_amount = 0

                    # =====================================
                    # 9. RIGHT CLICK
                    # =====================================

                    if fist_pose:

                        status = "RIGHT CLICK MODE"

                        current_time = time.time()

                        if (
                            not right_click_active
                            and current_time - last_click_time > CLICK_DELAY
                        ):

                            pyautogui.rightClick()

                            last_click_time = current_time

                            print("RIGHT CLICK!")

                        right_click_active = True

                    else:

                        right_click_active = False

                    # =====================================
                    # 10. LEFT CLICK
                    # =====================================

                    if pinch_distance < 0.04:

                        status = "LEFT CLICK MODE"

                        current_time = time.time()

                        if (
                            not pinch_active
                            and current_time - last_click_time > CLICK_DELAY
                        ):

                            pyautogui.click()

                            last_click_time = current_time

                            print("LEFT CLICK!")

                        pinch_active = True

                    elif pinch_distance > 0.06:

                        pinch_active = False

                    # =====================================
                    # 11. CURSOR MOVEMENT
                    # =====================================

                    if not fist_pose and not pinch_active:

                        x = int(
                            hand[8].x * screen_width
                        )

                        y = int(
                            hand[8].y * screen_height
                        )

                        x = max(
                            0,
                            min(screen_width - 1, x)
                        )

                        y = max(
                            0,
                            min(screen_height - 1, y)
                        )

                        curr_x = prev_x + (
                            x - prev_x
                        ) / smoothening

                        curr_y = prev_y + (
                            y - prev_y
                        ) / smoothening

                        pyautogui.moveTo(
                            int(curr_x),
                            int(curr_y)
                        )

                        prev_x = curr_x
                        prev_y = curr_y

                        if not scroll_pose:
                            status = "MOUSE ACTIVE"

                # =====================================
                # 12. DRAW LANDMARKS
                # =====================================

                for landmark in hand:

                    cx = int(landmark.x * w)
                    cy = int(landmark.y * h)

                    cv2.circle(
                        frame,
                        (cx, cy),
                        5,
                        (0, 255, 0),
                        -1
                    )

                # Draw index fingertip
                index_cx = int(hand[8].x * w)
                index_cy = int(hand[8].y * h)

                cv2.circle(
                    frame,
                    (index_cx, index_cy),
                    12,
                    (255, 0, 255),
                    cv2.FILLED
                )

            else:

                pinch_active = False
                right_click_active = False
                previous_scroll_y = None
                scroll_amount = 0

            # =====================================
            # 13. DISPLAY STATUS
            # =====================================

            cv2.putText(
                frame,
                "AI VIRTUAL MOUSE",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 0),
                2
            )

            cv2.putText(
                frame,
                status,
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "AI Virtual Mouse",
                frame
            )

            # Press Q to exit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

finally:

    cap.release()
    cv2.destroyAllWindows()

    print("AI VIRTUAL MOUSE STOPPED")
