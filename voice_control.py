
import speech_recognition as sr
import sounddevice as sd
import threading


class VoiceController:

    def __init__(self, command_callback):

        self.recognizer = sr.Recognizer()
        self.command_callback = command_callback

        self.running = False
        self.thread = None
        self.lock = threading.Lock()

    def start(self):

        with self.lock:

            if self.running:
                return

            if self.thread and self.thread.is_alive():
                print("Previous voice session is still stopping.")
                return

            self.running = True

            self.thread = threading.Thread(
                target=self.listen,
                daemon=True
            )

            self.thread.start()

        print("Voice control started!")

    def stop(self):

        self.running = False
        print("Voice control stopping...")

    def listen(self):

        sample_rate = 16000

        while self.running:

            try:

                print("Listening...")

                recording = sd.rec(
                    int(4 * sample_rate),
                    samplerate=sample_rate,
                    channels=1,
                    dtype="int16"
                )

                sd.wait()

                if not self.running:
                    break

                audio = sr.AudioData(
                    recording.tobytes(),
                    sample_rate,
                    2
                )

                command = self.recognizer.recognize_google(
                    audio,
                    language="en-IN"
                ).lower()

                print("You said:", command)

                commands = [
                    "start mouse",
                    "stop mouse",
                    "open browser",
                    "take screenshot",
                    "exit application"
                ]

                for item in commands:

                    if item in command:

                        if self.running:
                            self.command_callback(item)

                        break

            except sr.UnknownValueError:

                print("Could not understand. Try again.")

            except sr.RequestError as error:

                print("Speech recognition error:", error)

            except Exception as error:

                if self.running:
                    print("Voice error:", error)

        self.running = False
        print("Voice control stopped.")
