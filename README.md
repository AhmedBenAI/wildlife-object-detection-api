# Wildlife Object Detection – Flask Deployment (TensorFlow 2 Serving)

This repository contains a complete **Flask-based deployment** of the wildlife object detection model trained in the companion project:

👉 **Training Repository:**  
https://github.com/AhmedBenAI/wildlife-object-detection-tf2

In that project, the dataset was prepared, cleaned, annotated, split, converted to TFRecords, and used to train two TensorFlow 2 Object Detection models (SSD ResNet50 V1 FPN & EfficientDet D1).  
This repository focuses exclusively on **serving the trained models** via a web interface and REST API.

---

## 1. Overview

This deployment application provides:

- A Flask API and web UI for wildlife object detection  
- Support for TensorFlow 2 exported `saved_model` format  
- Docker + Docker Compose setup for easy deployment  
- Organized modular structure for maintainability  
- Upload interface for real-time object detection  
- REST endpoint for programmatic inference  

It is intended for demonstrations, research, or integration into production pipelines.

---

## 2. Repository Structure

```
.
├── saved_model/               # Exported TensorFlow 2 model (saved_model.pb)
│
├── app/
│   ├── app.py                 # Main Flask application
│   ├── inference.py           # TensorFlow inference logic
│   ├── routes.py              # Web routes + API endpoints
│   ├── requirements.txt       # Python dependencies
│   ├── metrics.csv            # Model metrics (optional)
│   ├── .gitignore
│   │
│   ├── data/
│   │   └── label_map.pbtxt    # Class definitions
│   │
│   ├── uploads/               # Processed uploaded images
│   ├── originals/             # Original uploaded images
│   │
│   ├── protos/                # TensorFlow protocol buffers
│   │
│   ├── core/                  # Core internal modules
│   │
│   ├── utils/                 # Helper functions
│   │
│   ├── templates/             # HTML templates (frontend)
│   └── static/                # CSS, JS, client-side assets
│
├── docker-compose.yml         # Runs Flask + TensorFlow Serving
└── Dockerfile                 # Builds the Flask API container
```

---

## 3. Relationship to the Training Repository

This deployment repo is a **direct continuation** of work done in:

➡️ **https://github.com/AhmedBenAI/wildlife-object-detection-tf2**

That project includes:

- Wildlife dataset creation & labeling  
- XML cleanup and preprocessing  
- TFRecord generation  
- Full training pipeline for two object detection models  
- Evaluation & TensorBoard analysis  
- Final SavedModel export  

The `saved_model/` folder in this repo contains the model exported from that training process.

---

## 4. Running Locally

### Install dependencies
```bash
cd app
pip install -r requirements.txt
```

### Ensure your model exists at:
```
saved_model/
    saved_model.pb
```

### Start the Flask server
```bash
python app.py
```

Visit:

```
http://127.0.0.1:5000/
```

---

## 5. Web Interface Usage

- Go to the homepage  
- Upload an image  
- The system detects wildlife classes such as:  
  - *StruthioCamelus*  
  - *OryxGazella*  
  - *PantheraLeo*  
- Results show bounding boxes + confidence scores  
- Processed images are saved in `app/uploads/`

---

## 6. API Usage

### **POST /predict**

Send an image:

```bash
curl -X POST http://127.0.0.1:5000/predict   -F "image=@your_image.jpg"
```

Example output:
```json
{
  "detections": [
    {
      "class": "OryxGazella",
      "score": 0.92,
      "bbox": [120, 48, 330, 275]
    }
  ]
}
```

---

## 7. Running with Docker + TensorFlow Serving

### Start using Docker Compose
```bash
docker-compose up --build
```

This starts:

- Flask Server (port 5000)  
- TensorFlow Serving (port 8501)  

Ensure the model is mounted to:

```
saved_model/
```

---

## 8. Replacing or Updating the Model

To use a newly trained model:

1. Train a new model in the training repo  
2. Export using `exporter_main_v2.py`  
3. Replace the current `saved_model/` directory
4. Restart Docker or Python:

```bash
docker-compose down
docker-compose up --build
```

No code changes required.

---

## 9. Dataset Notice

Due to size restrictions, the training dataset (images + XML annotations) is **not included** in this repo or the training repo.  
To retrain:

- Provide your own dataset  
- Follow the workflow in the training repository  

---

## 10. Credits

Developed by **Ahmed Bendimered**

Built with:

- TensorFlow 2 Object Detection API  
- Flask  
- Docker & TensorFlow Serving  

---
