
import cv2

print("Starting webcam...")

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Webcam not detected!")
    exit()

print("Webcam connected successfully!")

while True:
    success, frame = cap.read()

    if not success:
        print("Cannot read webcam frame")
        break

    cv2.imshow("AI Virtual Mouse - Webcam", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

print("Webcam closed!")
