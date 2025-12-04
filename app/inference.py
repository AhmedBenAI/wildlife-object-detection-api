import numpy as np
import tensorflow as tf
import time
import cv2
import json
import csv
from PIL import Image
import grpc
import logging
from collections import defaultdict, Counter
from tensorflow_serving.apis import predict_pb2, prediction_service_pb2_grpc
import pandas as pd

from utils import label_map_util, visualization_utils as viz_utils
from core.standard_fields import DetectionResultFields as dt_fields

# ----------------------------- LOGGER SETUP -----------------------------
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')
logger = logging.getLogger(__name__)
# ------------------------------------------------------------------------

# Label map setup
PATH_TO_LABELS = "./data/label_map.pbtxt"
NUM_CLASSES = 3
label_map = label_map_util.load_labelmap(PATH_TO_LABELS)
categories = label_map_util.convert_label_map_to_categories(label_map, max_num_classes=NUM_CLASSES, use_display_name=True)
category_index = label_map_util.create_category_index(categories)
logger.info("Label map loaded and category index created.")

def allowed_file(filename, allowed_extensions):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def get_stub(host='127.0.0.1', port='8500'):
    logger.info(f"Creating gRPC channel to {host}:{port}")
    channel = grpc.insecure_channel(f'{host}:{port}')
    return prediction_service_pb2_grpc.PredictionServiceStub(channel)

def load_image_into_numpy_array(image):
    (im_width, im_height) = image.size
    return np.array(image.getdata()).reshape((im_height, im_width, 3)).astype(np.uint8)

def load_input_tensor(input_image):
    logger.debug("Converting image to tensor.")
    image_np = load_image_into_numpy_array(input_image)
    image_np_expanded = np.expand_dims(image_np, axis=0).astype(np.uint8)
    return tf.make_tensor_proto(image_np_expanded)

def save_metrics_to_csv(entry, metrics_csv_path):
    try:
        with open(metrics_csv_path, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                entry["timestamp"],
                entry["model_name"],
                entry["image_name"],
                entry["inference_time_ms"],
                entry["fps"],
                json.dumps(entry["detections"]),
                json.dumps(entry["class_counts"]),
                json.dumps(entry["class_confidences"])
            ])
        logger.info(f"Metrics saved to CSV for image: {entry['image_name']}")
    except Exception as e:
        logger.error(f"Failed to save metrics to CSV: {e}")

def perform_inference(frame, image_name, metrics_csv_path, model_name='ED'):
    logger.info(f"Performing inference on image: {image_name}")
    
    channel = grpc.insecure_channel('tf_serving_model:8500', options=(('grpc.enable_http_proxy', 0),))
    stub = prediction_service_pb2_grpc.PredictionServiceStub(channel)

    request = predict_pb2.PredictRequest()
    request.model_spec.name = model_name

    cv2_im = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(cv2_im)
    input_tensor = load_input_tensor(image)
    request.inputs['input_tensor'].CopyFrom(input_tensor)

    start_time = time.time()
    try:
        result = stub.Predict(request, 60.0)
        inference_time = round((time.time() - start_time) * 1000, 2)
        fps = round(1000.0 / inference_time, 2) if inference_time > 0 else 0.0
        logger.info(f"Inference completed in {inference_time}ms | FPS: {fps}")
    except grpc.RpcError as e:
        logger.error(f"gRPC request failed: {e}")
        return frame  # Return original frame if error occurs

    image_np = load_image_into_numpy_array(image)

    output_dict = {
        'detection_classes': np.squeeze(result.outputs[dt_fields.detection_classes].float_val).astype(np.uint8),
        'detection_boxes': np.reshape(result.outputs[dt_fields.detection_boxes].float_val, (-1, 4)),
        'detection_scores': np.squeeze(result.outputs[dt_fields.detection_scores].float_val)
    }

    detections, class_counts, class_confidences = [], Counter(), defaultdict(list)
    for cls_id, score in zip(output_dict['detection_classes'], output_dict['detection_scores']):
        if score > 0.75:
            class_name = category_index.get(int(cls_id), {}).get("name", f"class_{cls_id}")
            rounded_score = round(score, 3)
            detections.append({"class": class_name, "score": rounded_score})
            class_counts[class_name] += 1
            class_confidences[class_name].append(rounded_score)

    logger.info(f"Detections found: {dict(class_counts)}")

    metrics_entry = {
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
        "model_name": model_name,
        "image_name": image_name,
        "inference_time_ms": inference_time,
        "fps": fps,
        "detections": detections,
        "class_counts": dict(class_counts),
        "class_confidences": dict(class_confidences)
    }

    save_metrics_to_csv(metrics_entry, metrics_csv_path)

    annotated_image = viz_utils.visualize_boxes_and_labels_on_image_array(
        image_np,
        output_dict['detection_boxes'],
        output_dict['detection_classes'],
        output_dict['detection_scores'],
        category_index,
        use_normalized_coordinates=True,
        max_boxes_to_draw=200,
        min_score_thresh=0.3,
        agnostic_mode=False
    )

    logger.info(f"Annotated image ready for display.")
    return cv2.cvtColor(annotated_image, cv2.COLOR_RGB2BGR)
