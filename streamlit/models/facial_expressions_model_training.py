import os

import cv2
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
from tensorflow.keras.layers import (Conv2D, Dense, Dropout, Flatten,
                                     MaxPooling2D)
from tensorflow.keras.models import Sequential
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.utils import to_categorical


# Function to load data from a directory
def load_data_from_dir(data_dir, img_size=(48, 48)):
    X, y = [], []
    label_map = {
        "angry": 0,
        "disgust": 1,
        "fear": 2,
        "happy": 3,
        "sad": 4,
        "surprise": 5,
        "neutral": 6,
    }

    for emotion, label in label_map.items():
        folder_path = os.path.join(data_dir, emotion)
        if not os.path.exists(folder_path):
            print(
                f"Warning: Folder not found for emotion '{emotion}' in {data_dir}"
            )
            continue
        for img_name in os.listdir(folder_path):
            img_path = os.path.join(folder_path, img_name)
            try:
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                img = cv2.resize(img, img_size)
                X.append(img)
                y.append(label)
            except Exception as e:
                print(f"Error loading image {img_path}: {e}")

    X = np.array(X).reshape(-1, img_size[0], img_size[1], 1) / 255.0
    y = np.array(y)
    return X, y


# Model definition
def build_model(input_shape, num_classes):
    model = Sequential(
        [
            Conv2D(32, (3, 3), activation="relu", input_shape=input_shape),
            MaxPooling2D((2, 2)),
            Conv2D(64, (3, 3), activation="relu"),
            MaxPooling2D((2, 2)),
            Flatten(),
            Dense(128, activation="relu"),
            Dropout(0.5),
            Dense(num_classes, activation="softmax"),
        ]
    )
    return model


# Main script
if __name__ == "__main__":
    train_dir = "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Emotion detection/data/train"
    test_dir = "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Emotion detection/data/test"
    img_size = (48, 48)
    batch_size = 32
    num_classes = 7

    # Load training and testing data
    print("Loading training data...")
    X_train, y_train = load_data_from_dir(train_dir, img_size=img_size)
    print(f"Training data loaded: {X_train.shape}, {y_train.shape}")

    print("Loading testing data...")
    X_test, y_test = load_data_from_dir(test_dir, img_size=img_size)
    print(f"Testing data loaded: {X_test.shape}, {y_test.shape}")

    # Convert labels to categorical format
    y_train = to_categorical(y_train, num_classes=num_classes)
    y_test = to_categorical(y_test, num_classes=num_classes)

    # Data augmentation
    datagen = ImageDataGenerator(
        rotation_range=10,
        width_shift_range=0.1,
        height_shift_range=0.1,
        horizontal_flip=True,
    )
    datagen.fit(X_train)

    # Build and compile model
    print("Building model...")
    model = build_model(
        input_shape=(img_size[0], img_size[1], 1), num_classes=num_classes
    )
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    # Train model
    print("Training model...")
    history = model.fit(
        datagen.flow(X_train, y_train, batch_size=batch_size),
        validation_data=(X_test, y_test),
        epochs=25,
        verbose=1,
    )

    # Save model
    model.save("facial_expression_model_2.h5")
    print("Model saved as 'facial_expression_model_2.h5'")

    # Evaluate model
    print("Evaluating model...")
    y_pred = np.argmax(model.predict(X_test), axis=1)
    y_true = np.argmax(y_test, axis=1)
    print("\nClassification Report:")
    print(classification_report(y_true, y_pred))

    # Plot confusion matrix
    conf_matrix = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(8, 6))
    plt.imshow(conf_matrix, cmap="Blues")
    plt.title("Confusion Matrix")
    plt.colorbar()
    plt.ylabel("True Labels")
    plt.xlabel("Predicted Labels")
    plt.savefig("confusion_matrix.png")
    print("Confusion matrix saved as 'confusion_matrix.png'")
