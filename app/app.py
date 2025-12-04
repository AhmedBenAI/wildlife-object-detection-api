from flask import Flask
from routes import register_routes
import os
import pandas as pd  # Needed for initializing the CSV with headers
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s')

# Create a Flask app instance
app = Flask(__name__)

# Set configuration values for folders and file types
app.config['ORIGINALS_FOLDER'] = os.path.join(app.root_path, 'originals')  # Folder to store original images
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'uploads')      # Folder to store uploaded images
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg'}                 # Allowed image file types for upload
app.config['METRICS_CSV'] = "metrics.csv"                                 # Path to the CSV file storing metrics

# Create the folders if they don't exist
for folder in [app.config['ORIGINALS_FOLDER'], app.config['UPLOAD_FOLDER']]:
    if not os.path.exists(folder):
        os.makedirs(folder)
        logging.info(f"Created folder: {folder}")
    else:
        logging.info(f"Folder already exists: {folder}")

# Initialize the metrics CSV file with a header if it doesn't exist
if not os.path.exists(app.config['METRICS_CSV']):
    metrics_columns = [
        'timestamp', 'model_name', 'image_name', 'inference_time_ms',
        'fps', 'detections', 'class_counts', "class_confidences"
    ]
    df = pd.DataFrame(columns=metrics_columns)
    df.to_csv(app.config['METRICS_CSV'], index=False, header=True)
    logging.info(f"Initialized metrics CSV with headers: {app.config['METRICS_CSV']}")
else:
    logging.info(f"Metrics CSV already exists: {app.config['METRICS_CSV']}")

# Register routes from a separate module (routes.py)
register_routes(app)
logging.info("Routes registered successfully.")

# Run the Flask app
if __name__ == '__main__':
    logging.info("Starting Flask app on http://0.0.0.0:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
