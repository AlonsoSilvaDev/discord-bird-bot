from functools import lru_cache
from threading import Lock

from keras.models import load_model  # TensorFlow is required for Keras to work
from PIL import Image, ImageOps  # Install pillow instead of PIL
import numpy as np

# Several images can arrive at once: load and use the model one at a time
model_lock = Lock()


@lru_cache(maxsize=None)
def load_resources(model_path, labels_path):
    """Load the model and the labels only the first time they are needed."""
    model = load_model(model_path, compile=False)
    with open(labels_path, "r", encoding="utf-8") as file:
        # Each line looks like "0 Sparrow": keep only the name
        class_names = [line.strip().split(" ", 1)[1] for line in file if line.strip()]
    return model, class_names


def get_class(model_path, labels_path, image_path):
    data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)
    with Image.open(image_path) as original:
        image = original.convert("RGB")

    size = (224, 224)
    image = ImageOps.fit(image, size, Image.Resampling.LANCZOS)

    image_array = np.asarray(image)

    normalized_image_array = (image_array.astype(np.float32) / 127.5) - 1

    data[0] = normalized_image_array

    with model_lock:
        model, class_names = load_resources(model_path, labels_path)
        prediction = model.predict(data)

    index = np.argmax(prediction)
    class_name = class_names[index]
    confidence_score = float(prediction[0][index])

    return class_name, confidence_score
