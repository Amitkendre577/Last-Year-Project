import cv2
import dlib
import numpy as np
from datetime import datetime
import pytz
from tkinter import Tk, Label, Button
from PIL import Image, ImageTk
import threading
import openpyxl

# Load pre-trained face detector and face recognition model
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
facerec = dlib.face_recognition_model_v1("dlib_face_recognition_resnet_model_v1.dat")

# Load images of known persons and their names
known_images = [
    cv2.imread("Amit_Kendre.jpg"),
    cv2.imread("Om_Karale.jpeg"),
    cv2.imread("Rizwan_Shaikh.jpeg"),
]

known_names = [
    "Amit_Kendre",
    "Om_Karale",
    "Rizwan_Shaikh",
]

# Extract face encodings of known persons
known_face_encodings = []
for image in known_images:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)
    for face in faces:
        landmarks = predictor(gray, face)
        face_encoding = np.array(facerec.compute_face_descriptor(image, landmarks))
        known_face_encodings.append(face_encoding)

# Function to recognize faces in a given image
def recognize_faces(image: np.ndarray) -> list:
    if image is None:
        raise ValueError("The image provided is None or not loaded correctly.")
    
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)

    recognized_faces = []
    for face in faces:
        landmarks = predictor(gray, face)
        face_encoding = np.array(facerec.compute_face_descriptor(image, landmarks))

        # Compare with known face encodings
        if known_face_encodings:
            known_face_encodings_array = np.array(known_face_encodings)
            matches = np.linalg.norm(known_face_encodings_array - face_encoding, axis=1)
            min_index = np.argmin(matches)
            min_distance = matches[min_index]

            # Threshold to consider a match
            if min_distance < 0.6:
                name = known_names[min_index]
            else:
                name = "Unknown"
        else:
            name = "Unknown"

        # Get face coordinates
        x, y, w, h = face.left(), face.top(), face.right(), face.bottom()
        recognized_faces.append({
            "name": name,
            "location": {"left": x, "top": y, "right": w, "bottom": h},
            "timestamp": get_current_time_in_ist()
        })

    return recognized_faces

# Get the current time in IST timezone
def get_current_time_in_ist() -> str:
    tz = pytz.timezone('Asia/Kolkata')
    return datetime.now(tz).isoformat()

# Function to log attendance to an Excel sheet
def log_attendance(face_name: str):
    current_time = get_current_time_in_ist()
    day = datetime.now().strftime('%A')  # Get the current day of the week

    # Load or create the Excel file
    try:
        workbook = openpyxl.load_workbook('attendancecampus2.xlsx')
        sheet = workbook.active
    except FileNotFoundError:
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        # Write headers
        sheet.append(["Name", "Day", "Timestamp"])

    # Log the attendance
    sheet.append([face_name, day, current_time])

    # Save the workbook
    workbook.save('attendancecampus2.xlsx')

# Tkinter-based application for face recognition
class FaceRecognitionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Face Recognition")
        self.root.geometry("800x600")
        
        self.label = Label(root)
        self.label.pack()
        
        self.button = Button(root, text="Start Recognition", command=self.start_recognition)
        self.button.pack()

        self.cap = cv2.VideoCapture(0)
        self.is_running = False
        self.logged_faces = set()  # Track already logged faces

    def update_frame(self):
        if not self.is_running:
            return
        ret, frame = self.cap.read()
        if ret:
            # Recognize faces in the current frame
            faces_data = recognize_faces(frame)
            
            # Draw the face name and bounding box on the frame
            for face_data in faces_data:
                x = face_data["location"]["left"]
                y = face_data["location"]["top"]
                w = face_data["location"]["right"]
                h = face_data["location"]["bottom"]
                name = face_data["name"]
                
                # Draw bounding box
                cv2.rectangle(frame, (x, y), (w, h), (0, 255, 0), 2)
                
                # Draw name of the person
                cv2.putText(frame, name, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)

                # Log attendance only if the face is recognized and not logged before
                if name != "Unknown" and name not in self.logged_faces:
                    log_attendance(name)
                    self.logged_faces.add(name)  # Add to the set

            # Display the frame in Tkinter window
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            imgtk = ImageTk.PhotoImage(image=img)
            self.label.imgtk = imgtk
            self.label.configure(image=imgtk)
        self.root.after(10, self.update_frame)

    def start_recognition(self):
        if not self.is_running:
            self.is_running = True
            self.update_frame()
            threading.Thread(target=self.recognize_faces_in_video).start()

    def recognize_faces_in_video(self):
        while self.is_running:
            ret, frame = self.cap.read()
            if ret:
                recognize_faces(frame)

    def stop_recognition(self):
        self.is_running = False
        self.cap.release()

    def close_app(self):
        self.stop_recognition()
        self.root.quit()

    def __del__(self):
        self.stop_recognition()

# Main Tkinter loop
def main():
    root = Tk()
    app = FaceRecognitionApp(root)
    
    # Bind the 'q' key to close the application and stop the camera
    root.bind('<q>', lambda event: app.close_app())
    
    root.mainloop()

if __name__ == "__main__":
    main()
