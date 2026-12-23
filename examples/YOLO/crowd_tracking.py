from collections import defaultdict
import cv2
import numpy as np
from ultralytics import YOLO

model = YOLO("yolo26s.pt")

video_path = "input_video_1.mp4"
cap = cv2.VideoCapture(video_path)

track_history = defaultdict(list)
last_seen = {}
MAX_LOST_FRAMES = 30
frame_idx = 0


def get_color_by_id(track_id: int):    
    np.random.seed(int(track_id))
    return tuple(int(c) for c in np.random.randint(50, 255, size=3))


while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_idx += 1

    results = model.track(
        frame,
        persist=True,
        classes=[0],
        imgsz=1920,
        conf=0.08,
        iou=0.5,
        tracker="bytetrack.yaml",
        verbose=False,
    )

    current_frame_ids = set()

    if results[0].boxes and results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy().astype(int)
        track_ids = results[0].boxes.id.int().cpu().tolist()

        for box, track_id in zip(boxes, track_ids):
            current_frame_ids.add(track_id)
            last_seen[track_id] = frame_idx

            x1, y1, x2, y2 = box

            pos_x = int((x1 + x2) / 2)
            pos_y = int(y2)

            track_history[track_id].append((pos_x, pos_y))

    lost_ids = [
        tid
        for tid, last_f in last_seen.items()
        if (frame_idx - last_f) > MAX_LOST_FRAMES
    ]
    for tid in lost_ids:
        track_history.pop(tid, None)
        last_seen.pop(tid, None)

    for track_id, points in track_history.items():
        if len(points) > 1 and track_id in current_frame_ids:
            color = get_color_by_id(track_id)
            pts_array = np.array(points, dtype=np.int32).reshape((-1, 1, 2))
            cv2.polylines(
                frame, [pts_array], isClosed=False, color=color, thickness=2
            )

    if results[0].boxes and results[0].boxes.id is not None:
        for box, track_id in zip(boxes, track_ids):
            x1, y1, x2, y2 = box
            color = get_color_by_id(track_id)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame,
                f"ID {track_id}",
                (x1, max(y1 - 6, 15)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                2,
            )

    cv2.imshow("Crowd Tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
