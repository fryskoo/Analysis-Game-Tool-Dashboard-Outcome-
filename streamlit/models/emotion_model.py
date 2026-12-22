import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
# Import necessary modules for LIME (optional if LIME is not used in this script)
from lime.lime_image import LimeImageExplainer
from skimage.segmentation import mark_boundaries, slic
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array, load_img


# Load the saved model
def load_emotion_model(model_path):
    """
    Load a pre-trained emotion detection model from the specified file path.

    :param model_path: Path to the pre-trained Keras model file (.h5).
    :type model_path: str
    :return: Loaded Keras model.
    :rtype: keras.models.Model
    :author: Neil Ross Daniel Manohar

    **Usage:**

    Load a model for emotion detection and use it to make predictions.

    **Example:**

    .. code-block:: python

        model = load_emotion_model('path/to/emotion_model.h5')

    **Details:**

    - The function uses Keras's `load_model` function to load the pre-trained model.
    - Prints a success message after loading the model.
    """
    model = load_model(model_path)
    print("Model loaded successfully!")
    return model


# Define class labels
CLASS_LABELS = [
    "Anger",
    "Disgust",
    "Fear",
    "Happy",
    "Neutral",
    "Sadness",
    "Surprise",
]


# Function to preprocess an image
def preprocess_image(image_path, target_size=(48, 48)):
    """
    Preprocess an input image for emotion detection.

    :param image_path: Path to the input image.
    :type image_path: str
    :param target_size: Target size for the image as (width, height). Defaults to (48, 48).
    :type target_size: tuple
    :return: Preprocessed image as a 4D NumPy array (batch_size, height, width, channels).
    :rtype: numpy.ndarray
    :author: Neil Ross Daniel Manohar

    **Usage:**

    Prepares an image by resizing, normalizing, and adding batch dimensions for model prediction.

    **Example:**

    .. code-block:: python

        preprocessed_img = preprocess_image('./data/happy_image.png')

    **Details:**

    - Loads the image in grayscale mode and resizes it to the target size.
    - Normalizes pixel values to the range [0, 1].
    - Adds batch and channel dimensions for compatibility with the model input.
    """
    img = load_img(
        image_path, color_mode="grayscale", target_size=target_size
    )  # Convert to grayscale
    img_array = img_to_array(img) / 255.0  # Normalize pixel values
    return img_array[
        np.newaxis, ..., np.newaxis
    ]  # Add batch and channel dimensions


# Predict emotions and calculate confidence scores
def predict_emotion(model, image_path):
    """
    Predict the emotion and calculate confidence scores for an input image.

    :param model: Pre-trained Keras model for emotion detection.
    :type model: keras.models.Model
    :param image_path: Path to the input image to predict emotion for.
    :type image_path: str
    :return: Predicted emotion label and confidence scores for all classes.
    :rtype: tuple (str, numpy.ndarray)
    :author: Neil Ross Daniel Manohar

    **Usage:**

    Use a pre-trained model to predict the emotion from an input image.

    **Example:**

    .. code-block:: python

        predicted_label, confidence_scores = predict_emotion(model, './data/surprised_image.png')

    **Details:**

    - Preprocesses the image using the `preprocess_image` function.
    - Uses the model to predict class probabilities.
    - Maps the predicted class index to its label and returns confidence scores.
    """
    img = preprocess_image(image_path)
    predictions = model.predict(img)  # make prediction using the loaded model
    confidence_scores = predictions[0]  # Extract individual class confidence
    predicted_class = (
        confidence_scores.argmax()
    )  # Get the class with the highest score
    predicted_label = CLASS_LABELS[predicted_class]

    return predicted_label, confidence_scores


# Main script to load model, preprocess image, and make predictions
def main():
    """
    Main script to predict emotion from an input image using a pre-trained model.

    :author: Neil Ross Daniel Manohar

    **Details:**

    - Specifies paths for the model and input image.
    - Loads the pre-trained model.
    - Predicts the emotion for the given image.
    - Prints the predicted label and confidence scores.
    """
    # Specify the model path and image path
    model_path = "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Emotion detection/model/emotion_detection_model_5.h5"
    image_path = "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Emotion detection/data/angry/im2.png"  # Replace with your image path

    # Load the model
    model = load_emotion_model(model_path)

    # Predict emotion
    predicted_label, confidence_scores = predict_emotion(model, image_path)

    # Print the results
    print(f"Predicted Emotion: {predicted_label}")
    print("Confidence Scores:")
    for label, score in zip(CLASS_LABELS, confidence_scores):
        print(f"{label}: {score:.2f}")


if __name__ == "__main__":
    main()
