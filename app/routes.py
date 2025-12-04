from flask import render_template, request, redirect, url_for, send_from_directory, jsonify
from werkzeug.utils import secure_filename
from PIL import Image
import os
import numpy as np
import pandas as pd
import json
import logging

from inference import allowed_file, get_stub, perform_inference

# Configure logging
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s')

def register_routes(app):
    @app.route('/')
    def index():
        logging.info("Accessed index page")
        return render_template('index.html')

    @app.route('/upload', methods=['POST'])
    def upload():
        file = request.files['file']
        if file and allowed_file(file.filename, app.config['ALLOWED_EXTENSIONS']):
            filename = secure_filename(file.filename)
            path = os.path.join(app.config['ORIGINALS_FOLDER'], filename)
            file.save(path)
            logging.info(f"Uploaded and saved file: {filename} to {path}")
            return redirect(url_for('uploaded_file', filename=filename))
        else:
            logging.warning("Invalid file upload attempt")
            return "Invalid file type", 400

    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        image_path = os.path.join(app.config['ORIGINALS_FOLDER'], filename)
        if not os.path.exists(image_path):
            logging.error(f"File not found: {image_path}")
            return "Original file not found", 404

        output_filename = f"inferenced_{filename}"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)

        # Perform inference only if result doesn't exist
        if not os.path.exists(output_path):
            logging.info(f"Performing inference on: {filename}")
            stub = get_stub()
            image_np = np.array(Image.open(image_path))
            annotated = perform_inference(image_np, filename, app.config['METRICS_CSV'])
            Image.fromarray(annotated).save(output_path)
            logging.info(f"Inference completed and saved to: {output_path}")
        else:
            logging.info(f"Inference already exists for: {filename}, skipping...")

        return render_template('results.html',
                               original_filename=filename,
                               image_filename=output_filename)

    @app.route('/file/<filename>')
    def serve_uploaded_file(filename):
        logging.info(f"Serving uploaded file: {filename}")
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    @app.route('/image/<filename>')
    def serve_image(filename):
        logging.info(f"Serving original image: {filename}")
        return send_from_directory(app.config['ORIGINALS_FOLDER'], filename)

    @app.route('/metrics_data')
    def get_metrics_data():
        logging.info("Generating metrics data for dashboard")
        df = pd.read_csv(app.config['METRICS_CSV'])
        total_images = len(df)

        # Get all class names from the dataset
        all_class_names = list({cls for row in df['class_counts'] for cls in json.loads(row).keys()})
        detections_total = {cls: 0 for cls in all_class_names}
        confidences = {cls: [] for cls in all_class_names}

        # Accumulate detection and confidence values
        for _, row in df.iterrows():
            counts = json.loads(row['class_counts'])
            scores = json.loads(row['class_confidences'])
            for cls in counts:
                detections_total[cls] += int(counts[cls])
            for cls in scores:
                confidences[cls].extend(scores[cls])

        # Compute average confidences
        avg_confidences = {cls: round(sum(vals)/len(vals), 3) if vals else 0.0 for cls, vals in confidences.items()}
        avg_fps = round(df["fps"].astype(float).mean(), 2) if not df.empty else 0.0
        last = df.iloc[-1] if not df.empty else {}

        logging.info("Metrics data generated successfully")
        return jsonify({
            "total_images": total_images,
            "total_detections_per_class": detections_total,
            "avg_confidences_per_class": avg_confidences,
            "avg_fps": avg_fps,
            "last_image": {
                "image_name": last.get("image_name", "N/A"),
                "detections": json.loads(last["detections"]) if "detections" in last else []
            }
        })

    @app.route('/metrics')
    def metrics():
        logging.info("Accessed metrics dashboard")
        df = pd.read_csv(app.config['METRICS_CSV'])
        last_row = df.iloc[-1] if not df.empty else {}
        image_name = last_row.get("image_name", "N/A")
        output_filename = f"inferenced_{image_name}" if image_name != "N/A" else None
        return render_template("metrics.html", image_filename=output_filename)
