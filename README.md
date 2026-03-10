\# 🚦 AI Traffic Violation Detection System



An AI-powered computer vision system that uses YOLOv8 to find "motorcycle helmet violations" in traffic camera footage. It automatically records violations, takes pictures of evidence, and gives you a "live monitoring dashboard."



---



\# Features



\### AI Detection

\- Motorcycle detection

\- Rider detection

\- Helmet detection

\- License plate detection



\### Violation Detection

\- Detects rider without helmet

\- Associates rider with motorcycle

\- Tracks riders using YOLO tracking

\- Prevents duplicate violations with cooldown



\### Evidence Collection

\- Captures violation snapshot

\- Records timestamp

\- Extracts license plate

\- Stores violation logs



\### Dashboard

\- Live violation table

\- Snapshot preview

\- Plate number search

\- Violation analytics chart

\- Evidence details page



---





\# System Architecture



Traffic Camera Video

↓

YOLO Vehicle Detection

↓

YOLO Helmet Detection

↓

YOLO Tracking

↓

Violation Logic

↓

Snapshot + Plate Detection

↓

CSV Log

↓

Flask Backend

↓

Dashboard UI





---



\# Tech Stack



\### AI / Computer Vision

\- YOLOv8

\- OpenCV

\- Python



\### Backend

\- Flask



\### Frontend

\- HTML

\- JavaScript

\- Chart.js



\### Data Storage

\- CSV logs

\- Snapshot images



---



\# Project Structure



AI-Traffic-Violation-System



backend/

app.py



scripts/

detect\_violation.py



models/

helmet\_model.pt

license\_plate\_model.pt



outputs/

snapshots/

violations.csv



templates/

dashboard.html

violation.html



input\_videos/

test.mp4



README.md

requirements.txt





---



\# Installation



\### 1 Clone repository -> git clone https://github.com/yourusername/AI-Traffic-Violation-System.git



cd AI-Traffic-Violation-System





\### 2 Create virtual environment -> python -m venv venv (Python 3.9+)





\### 3 Activate environment -> venv\\Scripts\\activate (For windows)





\### 4 Install dependencies -> pip install -r requirements.txt





---



\# Run Violation Detection -> python scripts/detect\_violation.py





This will:



\- Detect helmet violations

\- Capture snapshots

\- Save logs in `outputs/violations.csv`



---



\# Run Dashboard -> python backend/app.py



Open in browser:

http://127.0.0.1:5000





---



\# Dashboard Features



\- View all violations

\- Search by license plate

\- View violation snapshots

\- Click snapshot for evidence page

\- Analytics chart of violations



---



\# Future Improvements



\- Real-time CCTV streaming

\- Multiple camera support

\- Automatic challan generation

\- Database storage (PostgreSQL)

\- Number plate OCR improvement

\- Deploy on cloud (AWS / GCP)



---



\# Demo



Example violation detection:



\- Rider without helmet detected

\- Snapshot captured

\- Plate extracted

\- Violation logged

\- Dashboard updated



---



\# Use Cases



\- Smart city traffic monitoring

\- Automated traffic enforcement

\- Road safety monitoring

\- AI-based surveillance systems



---



