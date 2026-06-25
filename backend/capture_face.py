import cv2
import os

def capture_face():
    # Save captured image here
    save_path = "known_faces/employee1.jpg"

    # Create folder if not exists
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    # Start webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("[ERROR] Could not access the camera.")
        return

    print("[INFO] Press 'c' to capture your face")
    print("[INFO] Press 'q' to quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to grab frame")
            break

        cv2.imshow("Register Face", frame)

        key = cv2.waitKey(1) & 0xFF

        # Capture on 'c'
        if key == ord('c'):
            cv2.imwrite(save_path, frame)
            print(f"[INFO] Employee face saved at: {save_path}")
            break

        # Quit on 'q'
        elif key == ord('q'):
            print("[INFO] Quit without saving.")
            break

    cap.release()
    cv2.destroyAllWindows()


# Auto-run the function when this file is executed
if __name__ == "__main__":
    capture_face()
