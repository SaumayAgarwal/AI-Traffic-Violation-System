import os
import cv2
import csv
import time
import easyocr
from ultralytics import YOLO
from datetime import datetime


COOLDOWN_SECONDS = 5
last_violation_time = 0
violated_ids = set()


reader = easyocr.Reader(['en'])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Output directories
output_dir = os.path.join(BASE_DIR, "outputs")
os.makedirs(output_dir, exist_ok=True)

snapshot_dir = os.path.join(output_dir, "snapshots")
os.makedirs(snapshot_dir, exist_ok=True)

# Load trained model
model_path = os.path.join(BASE_DIR, "models", "best.pt")
vehicle_model = YOLO("yolov8n.pt")  # COCO pretrained
plate_model_path = os.path.join(BASE_DIR, "models", "license_plate.pt")
plate_model = YOLO(plate_model_path)
helmet_model = YOLO(model_path)  

# Input video
video_path = os.path.join(BASE_DIR, "input_videos", "test.mp4")
cap = cv2.VideoCapture(video_path)


# Output video
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
video_output_path = os.path.join(output_dir, "output.mp4")
out = cv2.VideoWriter(video_output_path, fourcc, 20.0,
                      (int(cap.get(3)), int(cap.get(4))))

# CSV log file
csv_path = os.path.join(output_dir, "violations.csv")
csv_file = open(csv_path, mode='w', newline='')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(["ID","Time", "Plate", "Violation Type", "Image"])

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame = cv2.resize(frame, (960, 540))
    original_frame = frame.copy()
    
    vehicle_results = vehicle_model.track(frame, conf=0.4, persist=True, verbose=False)[0]
    helmet_results = helmet_model(frame, conf=0.25, verbose=False)[0]

    helmets = []
    motorcycles = []
    persons = []

    # --- VEHICLE MODEL (person & motorcycle) ---
    for box in vehicle_results.boxes:
        cls_id = int(box.cls[0])
        label = vehicle_model.names[cls_id]

        track_id = int(box.id[0]) if box.id is not None else -1

        x1, y1, x2, y2 = map(int, box.xyxy[0])

        if label == "person":
            persons.append((track_id, x1, y1, x2, y2))
            cv2.rectangle(frame, (x1,y1), (x2,y2), (255,0,0), 2)

        elif label == "motorcycle":
            motorcycles.append((x1, y1, x2, y2))
            cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,255), 2)


    # --- HELMET MODEL ---
    for box in helmet_results.boxes:
        cls_id = int(box.cls[0])
        label = helmet_model.names[cls_id]
        x1, y1, x2, y2 = map(int, box.xyxy[0])

        if label == "helmet":
            helmets.append((x1, y1, x2, y2))
            cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)


    # Simple violation logic:
    def is_person_on_bike(person_box, bike_box):
        _, px1, py1, px2, py2 = person_box
        bx1, by1, bx2, by2 = bike_box

        center_x = (px1 + px2) // 2
        center_y = (py1 + py2) // 2

        return bx1 < center_x < bx2 and by1 < center_y < by2


    current_time = time.time()

    for person in persons:
        track_id, px1, py1, px2, py2 = person
        if track_id in violated_ids:
            continue
        
        bike_crop = frame[py1:py2, px1:px2]
        plate_results = plate_model(bike_crop, conf=0.4, verbose=False)[0]
        violated_ids.add(track_id)

        plate_text = "UNKNOWN"

        for box in plate_results.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            plate_img = bike_crop[y1:y2, x1:x2]

            ocr_results = reader.readtext(plate_img)

            if ocr_results:
                plate_text = ocr_results[0][1]
                break

        for bike in motorcycles:
            if is_person_on_bike(person, bike):

                wearing_helmet = False

                for helmet in helmets:
                    if is_person_on_bike(person, helmet):
                        wearing_helmet = True
                        break

                if not wearing_helmet:
                    if current_time - last_violation_time > COOLDOWN_SECONDS:
                        last_violation_time = current_time

                        time_now = datetime.now().strftime("%H-%M-%S")
                        filename = f"violation_{time_now}.jpg"
                        filepath = os.path.join(snapshot_dir, filename)

                        # Crop violating person
                        _, px1, py1, px2, py2 = person
                        cropped = original_frame[py1:py2, px1:px2]

                        if cropped.size != 0:
                            cv2.putText(
                                cropped,
                                f"Time: {time_now}",
                                (10,30),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.7,
                                (0,0,255),
                                2
                            )
                            cv2.imwrite(filepath, cropped, [cv2.IMWRITE_JPEG_QUALITY, 100])

                        # Log CSV
                        csv_writer.writerow([track_id, time_now, plate_text, "Helmet Violation", filename])

                        # Draw RED box around violating person
                        cv2.rectangle(frame, (px1, py1), (px2, py2), (0, 0, 255), 3)

                        cv2.putText(frame, "HELMET VIOLATION",
                                    (px1, py1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.8, (0, 0, 255), 2)


    out.write(frame)

    cv2.imshow("Helmet Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()
csv_file.close()
cv2.destroyAllWindows()
