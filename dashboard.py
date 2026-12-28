
import cv2
import mediapipe as mp
import pyautogui
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from pathlib import Path
from datetime import datetime
import threading
import time
import math
import io
import csv
import queue
import webbrowser

from voice_control import VoiceController


class VirtualMouseDashboard:

    def __init__(self, root):

        self.root = root
        self.closing = False

        self.root.title("AI Virtual Mouse Dashboard")
        self.root.geometry("1200x900")
        self.root.configure(bg="#101827")
        self.root.minsize(1000, 750)

        self.screen_width, self.screen_height = pyautogui.size()
        pyautogui.FAILSAFE = True

        # CAMERA STATE

        self.running = False
        self.worker_finished = False
        self.stop_event = threading.Event()
        self.worker = None

        self.latest_frame = None
        self.frame_lock = threading.Lock()
        self.stats_lock = threading.Lock()

        self.status = "SYSTEM READY"
        self.fps = 0

        self.smoothening = 2
        self.scroll_sensitivity = 1800

        # VOICE CONTROL

        self.voice_command_queue = queue.Queue()

        self.voice_controller = VoiceController(
            self.voice_command_queue.put
        )

        self.voice_enabled = False

        # GESTURE SETTINGS

        self.cursor_enabled = True
        self.left_click_enabled = True
        self.right_click_enabled = True
        self.scroll_enabled = True

        # STATISTICS

        self.gesture_counts = {
            "MOUSE ACTIVE": 0,
            "LEFT CLICK MODE": 0,
            "RIGHT CLICK MODE": 0,
            "SCROLL MODE": 0
        }

        # HISTORY

        self.gesture_history = []
        self.last_counted_status = None
        self.history_displayed = 0

        self.setup_ui()

        # CORRECT WINDOW CLOSE EVENT

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_app
        )

        self.root.bind(
            "<Escape>",
            self.emergency_stop
        )

        self.root.after(30, self.update_preview)
        self.root.after(100, self.process_voice_commands)

    # =====================================
    # USER INTERFACE
    # =====================================

    def setup_ui(self):

        header = tk.Frame(
            self.root,
            bg="#17243a",
            height=80
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="AI VIRTUAL MOUSE",
            font=("Arial", 24, "bold"),
            fg="#38bdf8",
            bg="#17243a"
        ).pack(pady=(12, 0))

        tk.Label(
            header,
            text="Real-Time Hand Gesture Recognition System",
            font=("Arial", 10),
            fg="white",
            bg="#17243a"
        ).pack()

        main = tk.Frame(
            self.root,
            bg="#101827"
        )

        main.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        # LEFT PANEL

        left = tk.Frame(
            main,
            bg="#17243a"
        )

        left.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 15)
        )

        tk.Label(
            left,
            text="LIVE CAMERA FEED",
            font=("Arial", 14, "bold"),
            fg="white",
            bg="#17243a"
        ).pack(pady=10)

        self.camera_label = tk.Label(
            left,
            text="Camera is currently stopped",
            font=("Arial", 14),
            fg="#94a3b8",
            bg="#0b1220"
        )

        self.camera_label.pack(
            padx=12,
            pady=5,
            fill="both",
            expand=True
        )

        # SYSTEM STATUS

        self.status_label = tk.Label(
            left,
            text="STATUS: SYSTEM READY",
            font=("Arial", 11, "bold"),
            fg="#38bdf8",
            bg="#17243a"
        )

        self.status_label.pack(pady=8)

        # GESTURE INDICATOR

        self.gesture_label = tk.Label(
            left,
            text="CURRENT GESTURE: WAITING",
            font=("Arial", 14, "bold"),
            fg="#facc15",
            bg="#0b1220",
            pady=12
        )

        self.gesture_label.pack(
            fill="x",
            padx=12,
            pady=5
        )

        # FPS

        self.fps_label = tk.Label(
            left,
            text="REAL-TIME FPS: 0",
            font=("Arial", 13, "bold"),
            fg="#22c55e",
            bg="#0b1220",
            pady=8
        )

        self.fps_label.pack(
            fill="x",
            padx=12,
            pady=5
        )

        # STATISTICS

        stats_frame = tk.Frame(
            left,
            bg="#0b1220"
        )

        stats_frame.pack(
            fill="x",
            padx=12,
            pady=5
        )

        tk.Label(
            stats_frame,
            text="GESTURE STATISTICS",
            font=("Arial", 12, "bold"),
            fg="#38bdf8",
            bg="#0b1220"
        ).pack(pady=5)

        stats_grid = tk.Frame(
            stats_frame,
            bg="#0b1220"
        )

        stats_grid.pack(
            fill="x",
            padx=5,
            pady=3
        )

        self.stat_labels = {}

        stat_items = [
            ("MOUSE ACTIVE", "Cursor movements"),
            ("LEFT CLICK MODE", "Left clicks"),
            ("RIGHT CLICK MODE", "Right clicks"),
            ("SCROLL MODE", "Scroll activations")
        ]

        for index, (key, description) in enumerate(stat_items):

            card = tk.Frame(
                stats_grid,
                bg="#17243a",
                padx=5,
                pady=5
            )

            card.grid(
                row=index // 2,
                column=index % 2,
                padx=4,
                pady=4,
                sticky="nsew"
            )

            tk.Label(
                card,
                text=description,
                fg="#94a3b8",
                bg="#17243a",
                font=("Arial", 8)
            ).pack()

            count_label = tk.Label(
                card,
                text="0",
                fg="#38bdf8",
                bg="#17243a",
                font=("Arial", 20, "bold")
            )

            count_label.pack()

            self.stat_labels[key] = count_label

        stats_grid.grid_columnconfigure(0, weight=1)
        stats_grid.grid_columnconfigure(1, weight=1)

        # HISTORY

        history_frame = tk.Frame(
            left,
            bg="#0b1220"
        )

        history_frame.pack(
            fill="x",
            padx=12,
            pady=(5, 10)
        )

        tk.Label(
            history_frame,
            text="RECENT GESTURE HISTORY",
            font=("Arial", 12, "bold"),
            fg="#38bdf8",
            bg="#0b1220"
        ).pack(pady=5)

        self.history_list = tk.Listbox(
            history_frame,
            height=5,
            bg="#17243a",
            fg="white",
            font=("Consolas", 9),
            selectbackground="#2563eb",
            relief="flat",
            borderwidth=0
        )

        self.history_list.pack(
            fill="x",
            padx=8,
            pady=5
        )

        # RIGHT PANEL

        right = tk.Frame(
            main,
            bg="#17243a",
            width=290
        )

        right.pack(
            side="right",
            fill="y"
        )

        right.pack_propagate(False)

        tk.Label(
            right,
            text="CONTROL PANEL",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="#17243a"
        ).pack(pady=15)

        # START BUTTON

        self.start_button = tk.Button(
            right,
            text="START VIRTUAL MOUSE",
            command=self.start_mouse,
            bg="#16a34a",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            pady=10
        )

        self.start_button.pack(
            fill="x",
            padx=18,
            pady=5
        )

        # STOP BUTTON

        self.stop_button = tk.Button(
            right,
            text="STOP VIRTUAL MOUSE",
            command=self.stop_mouse,
            bg="#dc2626",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            pady=10,
            state="disabled"
        )

        self.stop_button.pack(
            fill="x",
            padx=18,
            pady=5
        )

        # VOICE CONTROL

        self.voice_button = tk.Button(
            right,
            text="START VOICE CONTROL",
            command=self.toggle_voice,
            bg="#7c3aed",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            pady=10
        )

        self.voice_button.pack(
            fill="x",
            padx=18,
            pady=8
        )

        self.voice_status_label = tk.Label(
            right,
            text="VOICE: OFF",
            fg="#facc15",
            bg="#17243a",
            font=("Arial", 10, "bold")
        )

        self.voice_status_label.pack(pady=3)

        tk.Label(
            right,
            text="VOICE COMMANDS",
            fg="#38bdf8",
            bg="#17243a",
            font=("Arial", 11, "bold")
        ).pack(pady=(8, 4))

        commands = [
            "Start mouse",
            "Stop mouse",
            "Open browser",
            "Take screenshot",
            "Exit application"
        ]

        for command in commands:

            tk.Label(
                right,
                text=command,
                fg="white",
                bg="#17243a",
                font=("Arial", 9)
            ).pack(anchor="w", padx=18, pady=2)

        # CURSOR SPEED

        tk.Label(
            right,
            text="CURSOR SPEED",
            fg="white",
            bg="#17243a",
            font=("Arial", 11, "bold")
        ).pack(pady=(15, 5))

        self.cursor_scale = tk.Scale(
            right,
            from_=1,
            to=20,
            orient="horizontal",
            bg="#17243a",
            fg="white",
            highlightthickness=0,
            command=self.change_cursor_sensitivity
        )

        self.cursor_scale.set(2)

        self.cursor_scale.pack(
            fill="x",
            padx=18
        )

        tk.Label(
            right,
            text="Lower value = Faster cursor",
            fg="#94a3b8",
            bg="#17243a",
            font=("Arial", 8)
        ).pack()

        # SCROLL SPEED

        tk.Label(
            right,
            text="SCROLL SPEED",
            fg="white",
            bg="#17243a",
            font=("Arial", 11, "bold")
        ).pack(pady=(12, 5))

        self.scroll_scale = tk.Scale(
            right,
            from_=200,
            to=3000,
            orient="horizontal",
            bg="#17243a",
            fg="white",
            highlightthickness=0,
            command=self.change_scroll_sensitivity
        )

        self.scroll_scale.set(1800)

        self.scroll_scale.pack(
            fill="x",
            padx=18
        )

        # GESTURE INSTRUCTIONS

        tk.Label(
            right,
            text="GESTURE CONTROLS",
            fg="#38bdf8",
            bg="#17243a",
            font=("Arial", 12, "bold")
        ).pack(pady=(15, 5))

        gestures = [
            "Index finger: Move cursor",
            "Thumb + index: Left click",
            "Two fingers: Scroll",
            "Closed fist: Right click"
        ]

        for gesture in gestures:

            tk.Label(
                right,
                text=gesture,
                fg="white",
                bg="#17243a",
                font=("Arial", 9),
                anchor="w"
            ).pack(
                fill="x",
                padx=15,
                pady=3
            )

        # GESTURE CUSTOMIZATION

        tk.Label(
            right,
            text="GESTURE CUSTOMIZATION",
            fg="#38bdf8",
            bg="#17243a",
            font=("Arial", 12, "bold")
        ).pack(pady=(15, 5))

        self.cursor_var = tk.BooleanVar(value=True)
        self.left_click_var = tk.BooleanVar(value=True)
        self.right_click_var = tk.BooleanVar(value=True)
        self.scroll_var = tk.BooleanVar(value=True)

        gesture_options = [
            ("Cursor Movement", self.cursor_var, "cursor"),
            ("Left Click", self.left_click_var, "left"),
            ("Right Click", self.right_click_var, "right"),
            ("Scrolling", self.scroll_var, "scroll")
        ]

        for label, variable, gesture in gesture_options:

            tk.Checkbutton(
                right,
                text=label,
                variable=variable,
                command=lambda g=gesture, v=variable:
                    self.toggle_gesture(g, v),
                bg="#17243a",
                fg="white",
                selectcolor="#0b1220",
                activebackground="#17243a",
                activeforeground="white",
                font=("Arial", 9)
            ).pack(
                anchor="w",
                padx=18,
                pady=2
            )

        # STATISTICS BUTTONS

        buttons = [
            ("RESET STATISTICS", self.reset_statistics, "#334155"),
            ("SAVE STATISTICS", self.save_statistics, "#2563eb"),
            ("SAVE GESTURE HISTORY", self.save_history, "#7c3aed"),
            ("CLEAR HISTORY", self.clear_history, "#475569")
        ]

        for label, command, color in buttons:

            tk.Button(
                right,
                text=label,
                command=command,
                bg=color,
                fg="white",
                font=("Arial", 9, "bold"),
                relief="flat",
                pady=8
            ).pack(
                fill="x",
                padx=18,
                pady=4
            )

        tk.Label(
            self.root,
            text="AI / ML PROJECT | PYTHON + OPENCV + MEDIAPIPE",
            fg="#64748b",
            bg="#101827",
            font=("Arial", 9)
        ).pack(pady=5)

    # =====================================
    # VOICE CONTROL
    # =====================================

    def toggle_voice(self):

        if self.closing:
            return

        if not self.voice_enabled:

            self.voice_controller.start()

            if not self.voice_controller.running:

                messagebox.showinfo(
                    "Voice Control",
                    "Voice control is still stopping. Please try again shortly."
                )
                return

            self.voice_enabled = True

            self.voice_button.config(
                text="STOP VOICE CONTROL",
                bg="#dc2626"
            )

            self.voice_status_label.config(
                text="VOICE: LISTENING",
                fg="#22c55e"
            )

        else:

            self.voice_enabled = False
            self.voice_controller.stop()

            self.voice_button.config(
                text="START VOICE CONTROL",
                bg="#7c3aed"
            )

            self.voice_status_label.config(
                text="VOICE: OFF",
                fg="#facc15"
            )

    def process_voice_commands(self):

        if self.closing:
            return

        try:

            while True:

                command = self.voice_command_queue.get_nowait()

                print("Executing voice command:", command)

                if command == "start mouse":

                    self.start_mouse()

                elif command == "stop mouse":

                    self.stop_mouse()

                elif command == "open browser":

                    webbrowser.open("https://www.google.com")

                elif command == "take screenshot":

                    try:

                        filename = Path(__file__).parent / (
                            "screenshot_" +
                            datetime.now().strftime("%Y%m%d_%H%M%S") +
                            ".png"
                        )

                        screenshot = pyautogui.screenshot()
                        screenshot.save(str(filename))

                        print("Screenshot saved:", filename)
                        self.status = "SCREENSHOT SAVED"

                    except Exception as error:

                        print("Screenshot error:", repr(error))

                        messagebox.showerror(
                            "Screenshot Error",
                            str(error)
                        )

                elif command == "exit application":

                    self.close_app()
                    return

        except queue.Empty:
            pass

        if not self.closing:

            self.root.after(
                100,
                self.process_voice_commands
            )

    # =====================================
    # SENSITIVITY
    # =====================================

    def change_cursor_sensitivity(self, value):

        self.smoothening = max(
            1,
            int(float(value))
        )

    def change_scroll_sensitivity(self, value):

        self.scroll_sensitivity = int(float(value))

    # =====================================
    # GESTURE CUSTOMIZATION
    # =====================================

    def toggle_gesture(self, gesture, variable):

        enabled = variable.get()

        if gesture == "cursor":
            self.cursor_enabled = enabled

        elif gesture == "left":
            self.left_click_enabled = enabled

        elif gesture == "right":
            self.right_click_enabled = enabled

        elif gesture == "scroll":
            self.scroll_enabled = enabled

        print(f"{gesture} enabled: {enabled}")

    # =====================================
    # STATISTICS
    # =====================================

    def reset_statistics(self):

        with self.stats_lock:

            for key in self.gesture_counts:
                self.gesture_counts[key] = 0

            self.last_counted_status = None

        self.update_statistics()

    def update_statistics(self):

        with self.stats_lock:
            counts = self.gesture_counts.copy()

        for key, label in self.stat_labels.items():
            label.config(text=str(counts[key]))

    def save_statistics(self):

        filename = Path(__file__).with_name(
            "gesture_statistics.csv"
        )

        try:

            with self.stats_lock:
                counts = self.gesture_counts.copy()

            with open(
                filename,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow(["Gesture", "Count"])

                for gesture, count in counts.items():
                    writer.writerow([gesture, count])

            messagebox.showinfo(
                "Saved",
                f"Statistics saved successfully!\n{filename}"
            )

        except Exception as error:

            messagebox.showerror(
                "Save Error",
                str(error)
            )

    # =====================================
    # GESTURE HISTORY
    # =====================================

    def record_history(self, status):

        gesture_names = {
            "MOUSE ACTIVE": "Cursor Movement",
            "LEFT CLICK MODE": "Left Click",
            "RIGHT CLICK MODE": "Right Click",
            "SCROLL MODE": "Scroll"
        }

        if status not in gesture_names:
            return

        event = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "gesture": gesture_names[status]
        }

        with self.stats_lock:
            self.gesture_history.append(event)

    def update_history_display(self):

        with self.stats_lock:
            history = self.gesture_history[-10:]

        if len(history) == self.history_displayed:
            return

        self.history_list.delete(0, tk.END)

        for event in reversed(history):

            self.history_list.insert(
                tk.END,
                f"{event['time']} | {event['gesture']}"
            )

        self.history_displayed = len(history)

    def save_history(self):

        filename = Path(__file__).with_name(
            "gesture_history.csv"
        )

        try:

            with self.stats_lock:
                history = list(self.gesture_history)

            with open(
                filename,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Date and Time",
                    "Gesture"
                ])

                for event in history:

                    writer.writerow([
                        event["time"],
                        event["gesture"]
                    ])

            messagebox.showinfo(
                "History Saved",
                f"Gesture history saved successfully!\n{filename}"
            )

        except Exception as error:

            messagebox.showerror(
                "Save Error",
                str(error)
            )

    def clear_history(self):

        if not messagebox.askyesno(
            "Clear History",
            "Are you sure you want to clear gesture history?"
        ):
            return

        with self.stats_lock:
            self.gesture_history.clear()

        self.history_list.delete(0, tk.END)
        self.history_displayed = 0

    # =====================================
    # FINGER DETECTION
    # =====================================

    @staticmethod
    def is_up(hand, tip, pip):

        return hand[tip].y < hand[pip].y

    # =====================================
    # START CAMERA
    # =====================================

    def start_mouse(self):

        if self.running or self.closing:
            return

        self.stop_event.clear()
        self.running = True
        self.worker_finished = False
        self.fps = 0

        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")

        self.status = "STARTING CAMERA..."

        self.worker = threading.Thread(
            target=self.process_camera,
            daemon=True
        )

        self.worker.start()

    # =====================================
    # STOP CAMERA
    # =====================================

    def stop_mouse(self):

        if self.running:

            self.status = "STOPPING..."
            self.stop_event.set()

    # =====================================
    # EMERGENCY STOP
    # =====================================

    def emergency_stop(self, event=None):

        if self.running:

            self.status = "EMERGENCY STOP ACTIVATED"
            self.stop_event.set()

            print("EMERGENCY STOP ACTIVATED!")

    # =====================================
    # CAMERA PROCESSING
    # =====================================

    def process_camera(self):

        cap = None

        try:

            model_path = Path(__file__).with_name(
                "hand_landmarker.task"
            )

            if not model_path.exists():

                raise FileNotFoundError(
                    "hand_landmarker.task was not found."
                )

            BaseOptions = mp.tasks.BaseOptions

            HandLandmarker = mp.tasks.vision.HandLandmarker

            HandLandmarkerOptions = (
                mp.tasks.vision.HandLandmarkerOptions
            )

            VisionRunningMode = mp.tasks.vision.RunningMode

            options = HandLandmarkerOptions(
                base_options=BaseOptions(
                    model_asset_path=str(model_path)
                ),
                running_mode=VisionRunningMode.VIDEO,
                num_hands=1
            )

            cap = cv2.VideoCapture(0)

            if not cap.isOpened():
                raise RuntimeError("Cannot open webcam.")

            prev_x, prev_y = 0, 0

            pinch_active = False
            right_click_active = False

            previous_scroll_y = None
            scroll_amount = 0

            last_click_time = 0
            click_delay = 0.5

            fps_start_time = time.monotonic()
            fps_frame_count = 0

            with HandLandmarker.create_from_options(options) as landmarker:

                while not self.stop_event.is_set():

                    success, frame = cap.read()

                    if not success:
                        raise RuntimeError(
                            "Unable to read webcam frame."
                        )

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

                    if result.hand_landmarks:

                        hand = result.hand_landmarks[0]

                        index_up = self.is_up(hand, 8, 6)
                        middle_up = self.is_up(hand, 12, 10)
                        ring_up = self.is_up(hand, 16, 14)
                        pinky_up = self.is_up(hand, 20, 18)

                        pinch_distance = math.hypot(
                            hand[4].x - hand[8].x,
                            hand[4].y - hand[8].y
                        )

                        finger_distance = math.hypot(
                            hand[8].x - hand[12].x,
                            hand[8].y - hand[12].y
                        )

                        # SCROLL

                        scroll_pose = (
                            self.scroll_enabled
                            and index_up
                            and middle_up
                            and not ring_up
                            and not pinky_up
                            and finger_distance > 0.08
                            and pinch_distance > 0.12
                        )

                        # FIST

                        fist_pose = (
                            self.right_click_enabled
                            and not index_up
                            and not middle_up
                            and not ring_up
                            and not pinky_up
                            and pinch_distance > 0.06
                        )

                        if scroll_pose:

                            status = "SCROLL MODE"

                            current_y = (
                                hand[8].y + hand[12].y
                            ) / 2

                            if previous_scroll_y is not None:

                                delta = previous_scroll_y - current_y

                                if abs(delta) > 0.003:

                                    scroll_amount += (
                                        delta * self.scroll_sensitivity
                                    )

                                    steps = int(scroll_amount)

                                    if steps != 0:

                                        pyautogui.scroll(steps)
                                        scroll_amount -= steps

                            previous_scroll_y = current_y

                            pinch_active = False
                            right_click_active = False

                        else:

                            previous_scroll_y = None
                            scroll_amount = 0

                            # RIGHT CLICK

                            if fist_pose:

                                status = "RIGHT CLICK MODE"

                                current_time = time.time()

                                if (
                                    not right_click_active
                                    and current_time - last_click_time > click_delay
                                ):

                                    pyautogui.rightClick()
                                    last_click_time = current_time

                                right_click_active = True

                            else:

                                right_click_active = False

                            # LEFT CLICK

                            if (
                                self.left_click_enabled
                                and pinch_distance < 0.04
                            ):

                                status = "LEFT CLICK MODE"

                                current_time = time.time()

                                if (
                                    not pinch_active
                                    and current_time - last_click_time > click_delay
                                ):

                                    pyautogui.click()
                                    last_click_time = current_time

                                pinch_active = True

                            elif pinch_distance > 0.06:

                                pinch_active = False

                            elif not self.left_click_enabled:

                                pinch_active = False

                            # CURSOR

                            if (
                                self.cursor_enabled
                                and not fist_pose
                                and not pinch_active
                            ):

                                x = int(hand[8].x * self.screen_width)
                                y = int(hand[8].y * self.screen_height)

                                x = max(0, min(self.screen_width - 1, x))
                                y = max(0, min(self.screen_height - 1, y))

                                smooth = self.smoothening

                                curr_x = prev_x + (x - prev_x) / smooth
                                curr_y = prev_y + (y - prev_y) / smooth

                                pyautogui.moveTo(
                                    int(curr_x),
                                    int(curr_y)
                                )

                                prev_x = curr_x
                                prev_y = curr_y

                                if status not in (
                                    "LEFT CLICK MODE",
                                    "RIGHT CLICK MODE"
                                ):

                                    status = "MOUSE ACTIVE"

                            elif (
                                not self.cursor_enabled
                                and status == "HAND NOT DETECTED"
                            ):

                                status = "HAND DETECTED"

                        # DRAW LANDMARKS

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

                    # RECORD GESTURE CHANGES

                    should_record = False

                    with self.stats_lock:

                        if status != self.last_counted_status:

                            if status in self.gesture_counts:

                                self.gesture_counts[status] += 1

                            self.last_counted_status = status
                            should_record = True

                    if should_record:
                        self.record_history(status)

                    # FPS

                    fps_frame_count += 1

                    elapsed_time = time.monotonic() - fps_start_time

                    if elapsed_time >= 1.0:

                        self.fps = round(
                            fps_frame_count / elapsed_time,
                            1
                        )

                        fps_frame_count = 0
                        fps_start_time = time.monotonic()

                    # CAMERA TEXT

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

                    cv2.putText(
                        frame,
                        f"FPS: {self.fps}",
                        (20, 110),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 255),
                        2
                    )

                    success, encoded = cv2.imencode(
                        ".jpg",
                        frame
                    )

                    if success:

                        with self.frame_lock:
                            self.latest_frame = encoded.tobytes()

                    self.status = status

        except Exception as error:

            self.status = f"ERROR: {error}"
            print("Camera Error:", repr(error))

        finally:

            if cap is not None:
                cap.release()

            with self.frame_lock:
                self.latest_frame = None

            self.worker_finished = True

    # =====================================
    # UPDATE PREVIEW
    # =====================================

    def update_preview(self):

        if self.closing:
            return

        with self.frame_lock:
            frame_data = self.latest_frame

        if frame_data is not None:

            try:

                image = Image.open(
                    io.BytesIO(frame_data)
                )

                photo = ImageTk.PhotoImage(image)

                self.camera_label.config(
                    image=photo,
                    text=""
                )

                self.camera_label.image = photo

            except Exception:
                pass

        self.status_label.config(
            text=f"STATUS: {self.status}"
        )

        gesture_colors = {
            "MOUSE ACTIVE": "#22c55e",
            "LEFT CLICK MODE": "#38bdf8",
            "RIGHT CLICK MODE": "#ef4444",
            "SCROLL MODE": "#a78bfa",
            "HAND NOT DETECTED": "#facc15",
            "HAND DETECTED": "#facc15"
        }

        self.gesture_label.config(
            text=f"CURRENT GESTURE: {self.status}",
            fg=gesture_colors.get(
                self.status,
                "#facc15"
            )
        )

        self.fps_label.config(
            text=f"REAL-TIME FPS: {self.fps}"
        )

        self.update_statistics()
        self.update_history_display()

        if self.running and self.worker_finished:
            self.on_stopped()

        if not self.closing:

            self.root.after(
                30,
                self.update_preview
            )

    # =====================================
    # AFTER STOP
    # =====================================

    def on_stopped(self):

        self.running = False
        self.worker_finished = False

        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")

        if self.status == "STOPPING...":
            self.status = "SYSTEM READY"

        self.status_label.config(
            text=f"STATUS: {self.status}"
        )

        self.camera_label.config(
            image="",
            text="Camera is currently stopped"
        )

        self.camera_label.image = None

    # =====================================
    # CLOSE APPLICATION
    # =====================================

    def close_app(self):

        if self.closing:
            return

        self.closing = True

        print("Closing AI Virtual Mouse...")

        # Stop voice listener

        self.voice_enabled = False

        if hasattr(self, "voice_controller"):
            self.voice_controller.stop()

        # Stop camera worker

        self.running = False
        self.stop_event.set()

        # Wait for camera thread to finish

        self.check_close()

    def check_close(self):

        if self.worker is not None and self.worker.is_alive():

            self.root.after(
                100,
                self.check_close
            )

        else:

            print("Camera stopped.")
            print("AI Virtual Mouse closed.")

            self.root.destroy()


# =====================================
# MAIN PROGRAM
# =====================================

if __name__ == "__main__":

    root = tk.Tk()

    app = VirtualMouseDashboard(root)

    root.mainloop()
