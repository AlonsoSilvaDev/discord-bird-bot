"""Trains the model on this computer with the photos in the "fotos" folder.

Put the photos in fotos/Sparrow, fotos/Pigeon and fotos/NoBird, then run:
    py -3.11 -m pipenv run python train.py
It keeps the part of the current model that "sees" the image and learns a new final part.
"""
import os
import shutil
import time

import numpy as np
from keras.layers import Dense, Dropout
from keras.models import Sequential, load_model
from keras.utils import set_random_seed
from PIL import Image, ImageOps

CLASSES = ["Sparrow", "Pigeon", "NoBird"]
MIN_PHOTOS = 20  # per class
PHOTOS = "fotos"
MODEL = "keras_model.h5"
LABELS = "labels.txt"
EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def prepare(path):
    """Same preparation that model.py applies to the photos of $check."""
    with Image.open(path) as original:
        image = original.convert("RGB")
    image = ImageOps.fit(image, (224, 224), Image.Resampling.LANCZOS)
    return np.asarray(image).astype(np.float32) / 127.5 - 1


def find_photos():
    found = {}
    for name in CLASSES:
        folder = os.path.join(PHOTOS, name)
        os.makedirs(folder, exist_ok=True)
        found[name] = sorted(os.path.join(folder, f) for f in os.listdir(folder)
                             if f.lower().endswith(EXTENSIONS))
    return found


def main():
    photos = find_photos()
    for name, paths in photos.items():
        print(f"{name}: {len(paths)} fotos")
    if any(len(paths) < MIN_PHOTOS for paths in photos.values()):
        raise SystemExit(f"Pon al menos {MIN_PHOTOS} fotos en cada carpeta dentro de '{PHOTOS}'.")

    set_random_seed(1)
    random = np.random.default_rng(1)
    current = load_model(MODEL, compile=False)
    extractor = current.layers[0]

    # One photo out of five of each class is kept apart to test the result
    train_x, train_y, test_x, test_y = [], [], [], []
    for label, name in enumerate(CLASSES):
        for position, index in enumerate(random.permutation(len(photos[name]))):
            image = prepare(photos[name][index])
            if position % 5 == 0:
                test_x.append(image)
                test_y.append(label)
            else:
                # The mirrored copy gives the model more examples
                train_x += [image, image[:, ::-1]]
                train_y += [label, label]

    train_features = extractor.predict(np.array(train_x))
    test_features = extractor.predict(np.array(test_x))

    head = Sequential([
        Dense(100, activation="relu", input_shape=(train_features.shape[1],)),
        Dropout(0.3),
        Dense(len(CLASSES), activation="softmax"),
    ])
    head.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    head.fit(train_features, np.array(train_y), epochs=40, batch_size=16, shuffle=True, verbose=0)

    guesses = np.argmax(head.predict(test_features), axis=1)
    print("\nResultado con fotos que el modelo no usó para aprender:")
    for label, name in enumerate(CLASSES):
        mine = guesses[np.array(test_y) == label]
        print(f"  {name}: {np.sum(mine == label)} de {len(mine)} correctas")

    # Keep a copy of the previous model before replacing it
    backup = os.path.join("backup", time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(backup)
    shutil.copy2(MODEL, backup)
    shutil.copy2(LABELS, backup)

    Sequential([extractor, head]).save(MODEL)
    with open(LABELS, "w", encoding="utf-8") as file:
        file.writelines(f"{label} {name}\n" for label, name in enumerate(CLASSES))
    print(f"\nModelo guardado. El anterior quedó en '{backup}'. Reinicia el bot.")


if __name__ == "__main__":
    main()
