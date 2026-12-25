
import tensorflow as tf
import numpy as np
from pathlib import Path
from tensorflow.keras.utils import load_img, img_to_array

gpus = tf.config.list_physical_devices("GPU")

for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)

print("Available GPUs:", gpus)

MODEL_PATH = Path(__file__).parent / "medical_modality_cnn.keras"

model = tf.keras.models.load_model(MODEL_PATH)

CLASS_NAMES = ["CT", "MRI", "US", "XRAY"]


def classify_modality(image_path):

    image = load_img(
        image_path,
        target_size=(128, 128),
        color_mode="rgb"
    )

    image = img_to_array(image)
    image = np.expand_dims(image, axis=0)

    prediction = model(image, training=False).numpy()[0]

    predicted_class = CLASS_NAMES[int(np.argmax(prediction))]
    confidence = float(np.max(prediction)) * 100

    return {
        "modality": predicted_class,
        "confidence": round(confidence, 2)
    }
