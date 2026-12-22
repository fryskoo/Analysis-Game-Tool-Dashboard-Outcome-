import os

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tensorflow as tf
import torch
from lime import lime_image
from lime.lime_image import LimeImageExplainer
from lime.lime_text import LimeTextExplainer
from PIL import Image
from skimage.segmentation import mark_boundaries, quickshift
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array, load_img
from transformers import RobertaForSequenceClassification, RobertaTokenizer

import streamlit as st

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

label_mapping = {
    "anger": 0,
    "disgust": 1,
    "fear": 2,
    "happiness": 3,
    "sadness": 4,
    "surprise": 5,
}
emotion_labels = list(
    label_mapping.keys()
)  # ['anger', 'disgust', 'fear', 'happy', 'sadness', 'surprise']


# Function to get the screenshot path using absolute path
def get_screenshot_path(videoname, video_time):
    """
    Generate the path to a screenshot based on video name and timestamp.

    Parameters:
        videoname (str): Name of the video file.
        video_time (float): Timestamp of the video.

    Returns:
        str: Absolute path to the screenshot.
    """
    screenshots_directory = os.path.abspath(r"./temp/screenshots")
    screenshot_filename = f"{videoname}_{video_time:.2f}.png"
    screenshot_path = os.path.join(screenshots_directory, screenshot_filename)
    print(
        f"Generated screenshot path: {screenshot_path}"
    )  # Log the screenshot path
    return screenshot_path


# Load image emotion detection model
def load_emotion_model(model_path):
    try:
        model = load_model(model_path)
        print("Emotion Model loaded successfully!")
        return model
    except Exception as e:
        print(f"Error loading emotion model: {e}")
        return None


def explain_sentiment_with_lime(text_list, model, tokenizer):
    # Tokenize the text and prepare it for the model
    inputs = tokenizer(
        text_list,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=512,
    )
    inputs = {key: value.to(model.device) for key, value in inputs.items()}

    # Use LIME's explainer
    explainer = LimeTextExplainer(class_names=emotion_labels)

    # Function to predict and return class probabilities
    def predict_fn(texts):
        encoding = tokenizer(
            texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        )
        with torch.no_grad():
            outputs = model(**encoding)
        logits = outputs.logits
        probabilities = torch.nn.functional.softmax(logits, dim=-1)
        return probabilities.cpu().numpy()

    # Explaining the sentence
    explanation = explainer.explain_instance(
        text_list[0], predict_fn, num_features=10
    )  # top 10 important words

    # Collect and return explanation details
    feature_weights = explanation.as_list()

    return feature_weights


def preprocess_image(image_path):
    """
    Preprocesses the image for feeding into the model.

    Parameters:
        image_path (str): Path to the input image.

    Returns:
        np.ndarray: Preprocessed image ready for model inference.
    """
    img = cv2.imread(image_path)  # Read the image
    print(
        f"Image shape before preprocessing: {img.shape}"
    )  # Print original image shape

    # Fixed target size for padding (3776, 3776)
    target_size = 3776
    height, width = img.shape[:2]

    # Calculate the padding for both height and width to achieve target size
    pad_top = (target_size - height) // 2
    pad_bottom = target_size - height - pad_top
    pad_left = (target_size - width) // 2
    pad_right = target_size - width - pad_left

    # Add padding to make the image (3776, 3776)
    img = cv2.copyMakeBorder(
        img,
        top=pad_top,
        bottom=pad_bottom,
        left=pad_left,
        right=pad_right,
        borderType=cv2.BORDER_CONSTANT,
        value=[0, 0, 0],  # Black padding
    )

    print(f"Image shape after padding: {img.shape}")  # Shape after padding

    # Resize the image to 48x48
    img = cv2.resize(img, (48, 48))
    print(f"Image shape after resizing: {img.shape}")  # Shape after resizing

    # Normalize pixel values to [0, 1]
    img = img.astype("float32") / 255.0
    img = cv2.cvtColor(
        img, cv2.COLOR_BGR2GRAY
    )  # Convert to grayscale if needed
    img = np.expand_dims(img, axis=-1)  # Add channel dimension
    img = np.expand_dims(img, axis=0)  # Add batch dimension

    return img


def predict_emotion(model, image_path):
    """
    Predicts the emotion from an image using the loaded model.

    Parameters:
        model (keras.Model): Loaded Keras model.
        image_path (str): Path to the image.

    Returns:
        tuple: Predicted emotion label and confidence scores.
    """
    try:
        img = preprocess_image(image_path)
        print(f"Image shape after preprocessing: {img.shape}")
        predictions = model.predict(img)
        confidence_scores = predictions[0]
        predicted_class = confidence_scores.argmax()
        predicted_label = CLASS_LABELS[predicted_class]
        return predicted_label, confidence_scores
    except Exception as e:
        raise RuntimeError(f"Error during prediction: {e}")


def preprocess_image_for_lime(image_path):
    """
    Preprocesses the image for LIME compatibility.

    Parameters:
        image_path (str): Path to the image.

    Returns:
        np.ndarray: Preprocessed RGB image array.
    """
    img = cv2.imread(image_path)  # Read image as RGB (default)
    img = cv2.resize(img, (48, 48))  # Resize to model input dimensions
    img = img.astype("float32") / 255.0  # Normalize
    return img


# LIME explainer for image-based emotion detection
def explain_image_with_lime(image_path, model):
    img = Image.open(image_path)

    # Ensure the image is in RGB
    if img.mode != "RGB":
        img = img.convert("RGB")

    # Convert to numpy array
    img_array = np.array(img)

    # Resize the image to 48x48 pixels for the model
    img_array = cv2.resize(img_array, (48, 48))

    # LIME requires images in RGB format, so no changes here
    def lime_predict(rgb_images):
        processed_images = []
        for rgb_img in rgb_images:
            # Convert to grayscale
            gray_img = cv2.cvtColor(rgb_img, cv2.COLOR_RGB2GRAY)
            gray_img = gray_img.astype("float32") / 255.0
            gray_img = np.expand_dims(
                gray_img, axis=-1
            )  # Add channel dimension
            processed_images.append(gray_img)
        processed_images = np.array(processed_images)
        return model.predict(processed_images)

    # Initialize LIME explainer
    explainer = lime_image.LimeImageExplainer()

    # Use LIME to explain the image
    explanation = explainer.explain_instance(
        img_array, lime_predict, top_labels=5, hide_color=0, num_samples=1000
    )

    return explanation


# Combine predictions from text and image
def combine_emotion_predictions(
    image_label, image_confidences, text_confidences, threshold=0.5
):
    label_mapping = {
        "anger": 0,
        "disgust": 1,
        "fear": 2,
        "happiness": 3,
        "sadness": 4,
        "surprise": 5,
        "neutral": 6,
    }
    CLASS_LABELS = list(label_mapping.keys())

    combined_confidence_scores = {}
    most_confident_emotion = None
    highest_combined_score = 0

    for label in CLASS_LABELS:
        image_confidence = image_confidences[label_mapping[label]]
        text_confidence = text_confidences.get(label, 0.0)

        if image_confidence > threshold and text_confidence > threshold:
            if image_label != label:
                priority_emotions = ["sadness", "happiness", "fear"]
                final_score = (
                    text_confidence
                    if label in priority_emotions
                    else image_confidence
                )
            else:
                final_score = max(image_confidence, text_confidence)
        elif image_confidence > threshold:
            final_score = image_confidence
        elif text_confidence > threshold:
            final_score = text_confidence
        else:
            final_score = 0.7 * image_confidence + 0.3 * text_confidence

        combined_confidence_scores[label] = final_score

        if final_score > highest_combined_score:
            highest_combined_score = final_score
            most_confident_emotion = label

    return combined_confidence_scores, most_confident_emotion


# Streamlit UI for rendering the interface
def render():
    st.title("Emotion and Sentiment Prediction")

    # Add page description using Markdown
    st.markdown(
        """
    This page offers the following functionalities:
    1. **Image-Based Emotion Prediction**:
        - Upload a transcript file.
        - View screenshots corresponding to specific times in the video.
        - Predict emotions from screenshots using a deep learning model.

    2. **Text-Based Sentiment Prediction**:
        - Predict sentiment from transcript sentences using a transformer-based model (Roberta).

    3. **Combine Image and Text Predictions**:
        - Combine predictions from both modalities to infer the most confident emotions.
    """,
        unsafe_allow_html=True,
    )

    # Image-based Emotion Prediction from screenshots
    st.header("Emotion Prediction from Image (Screenshot)")
    transcript_file = st.file_uploader(
        "Upload a Transcript File", type=["csv"]
    )
    transcript_df = None
    if transcript_file:
        transcript_path = os.path.join(
            "data", "uploaded_transcripts", transcript_file.name
        )
        os.makedirs(os.path.dirname(transcript_path), exist_ok=True)
        with open(transcript_path, "wb") as f:
            f.write(transcript_file.getbuffer())

        transcript_df = pd.read_csv(transcript_path)
        transcript_df["text"] = transcript_df["text"].fillna("").astype(str)

        # Select sentence
        sentence_index = st.selectbox(
            "Select a sentence:",
            transcript_df.index,
            format_func=lambda x: transcript_df.loc[x, "text"],
        )
        selected_row = transcript_df.loc[sentence_index]
        st.write(f"**Selected Sentence:** {selected_row['text']}")
        video_time = selected_row["video_time"]

        # Show screenshot and predict emotion
        videoname = "webcam_data_sound"
        screenshot_path = get_screenshot_path(videoname, video_time)

        if os.path.exists(screenshot_path):
            img = Image.open(screenshot_path)
            st.image(
                img,
                caption="Corresponding Screenshot",
                use_container_width=True,
            )

            model_path = "./models/emotion_detection_model_5.h5"
            model = load_emotion_model(model_path)
            image_label, image_confidence = None, None
            if model:
                image_label, image_confidence = predict_emotion(
                    model, screenshot_path
                )
                st.write(f"Predicted Emotion from Image: {image_label}")
                st.write("Confidence Scores from Image:")
                for label, score in zip(CLASS_LABELS, image_confidence):
                    st.write(f"{label}: {score:.2f}")

                # Ask if prediction is correct
                is_good_prediction_image = st.radio(
                    "Is this a good prediction?",
                    options=["Yes", "No"],
                    key="image_prediction_radio",
                )
                if is_good_prediction_image == "No":
                    # If prediction is not good, allow user to select correct emotion
                    selected_emotion = st.selectbox(
                        "Choose the correct emotion:", CLASS_LABELS
                    )
                    image_label = (
                        selected_emotion  # Update with user's selection
                    )
                    st.write(f"Updated Emotion Prediction: {image_label}")

                # LIME Explanation for Emotion Detection
                image_explanation = explain_image_with_lime(
                    screenshot_path, model
                )
                st.subheader(
                    "Image-based Emotion Prediction Explanation (LIME)"
                )
                st.write("Explanation for predicted emotions:")
                plt.imshow(image_explanation.image, cmap="gray")
                st.pyplot()

            else:
                st.error("Failed to load emotion model.")
        else:
            st.error(f"Screenshots not found at: {screenshot_path}")

    # Sentiment Prediction from Transcript Text
    st.header("Sentiment Prediction from Transcript Text")
    tokenizer = RobertaTokenizer.from_pretrained("roberta-base")
    model = RobertaForSequenceClassification.from_pretrained(
        "./models/roberta_multi_model_v6", from_tf=True
    )
    model.eval()

    # Sentiment Prediction and Explanation for Text
    if transcript_df is not None:
        sentence_text = selected_row["text"]

        # Predict sentiment from the text
        inputs = tokenizer(
            [sentence_text],
            padding=True,
            truncation=True,
            return_tensors="pt",
            max_length=512,
        )
        with torch.no_grad():
            outputs = model(**inputs)
            logits = outputs.logits
            probabilities = torch.nn.functional.softmax(logits, dim=-1)

        print(f"Model Output Shape: {probabilities.shape}")
        # Ensure the correct number of emotions (even if output differs)
        if probabilities.shape[1] != len(emotion_labels):
            raise ValueError(
                f"Model output shape mismatch: Expected {len(emotion_labels)} emotions, but got {probabilities.shape[1]}."
            )
        print(f"Model's Predicted Emotion Scores: {probabilities}")

        # Using the actual class names from model output
        sentiment_score = probabilities[0].numpy()
        predicted_sentiment = emotion_labels[np.argmax(sentiment_score)]

        st.write(f"Sentence: {sentence_text}")
        st.write(
            f"Predicted Sentiment from Sentence: {predicted_sentiment.capitalize()}"
        )
        for label, score in zip(emotion_labels, sentiment_score):
            st.write(f"{label.capitalize()}: {score:.2f}")

        # Ask if prediction is correct
        is_good_prediction_text = st.radio(
            "Is this a good prediction?",
            options=["Yes", "No"],
            key="text_prediction_radio",
        )
        if is_good_prediction_text == "No":
            # If prediction is not good, allow user to select the correct sentiment
            selected_sentiment = st.selectbox(
                "Choose the correct sentiment:", emotion_labels
            )
            predicted_sentiment = (
                selected_sentiment  # Update with user's selection
            )
            st.write(f"Updated Sentiment Prediction: {predicted_sentiment}")

        # Get LIME explanation for the sentence
        text_explanation = explain_sentiment_with_lime(
            [sentence_text], model, tokenizer
        )

        # Display LIME explanation in Streamlit
        st.subheader("Sentiment Prediction Explanation (LIME)")
        st.write("Explanation for sentiment prediction:")

        # Visualizing the most important words and their contributions to emotions
        for word, weight in text_explanation:
            st.markdown(f"**{word}**: ")
            for i, emotion in enumerate(emotion_labels):
                # Display each emotion contribution (positive or negative)
                contribution = weight * sentiment_score[i]
                st.markdown(f" - {emotion.capitalize()}: {contribution:.3f}")

    # Combination of Predictions
    st.header("Combination of Image and Text Emotion Predictions")

    if (
        "image_label" in locals()
        and image_confidence is not None
        and transcript_df is not None
    ):
        # Initialize lists to store results
        combined_predictions = []
        most_confident_emotions = []

        # Iterate through the rows of the transcript dataframe
        for _, row in transcript_df.iterrows():
            # Get text-based sentiment prediction and its confidence
            sentence_text = row["text"]
            inputs = tokenizer(
                [sentence_text],
                padding=True,
                truncation=True,
                return_tensors="pt",
                max_length=512,
            )
            with torch.no_grad():
                outputs = model(**inputs)
                logits = outputs.logits
                probabilities = torch.nn.functional.softmax(logits, dim=-1)

            sentiment_label = [
                "anger",
                "disgust",
                "fear",
                "happy",
                "neutral",
                "sadness",
                "surprise",
            ]
            sentiment_score = probabilities[0].numpy()
            predicted_sentiment = sentiment_label[np.argmax(sentiment_score)]

            # Create a dictionary of sentiment labels with their corresponding confidence
            text_confidences = dict(zip(sentiment_label, sentiment_score))

            # Use image-based emotion prediction
            image_label_for_row, image_confidence_for_row = (
                image_label,
                image_confidence,
            )

            # Pass both the image and text confidences to the combination function
            combined_prediction, most_confident_emotion = (
                combine_emotion_predictions(
                    image_label_for_row,
                    image_confidence_for_row,
                    text_confidences,
                )
            )

            combined_predictions.append(combined_prediction)
            most_confident_emotions.append(most_confident_emotion)

        # Add the combined predictions to the DataFrame
        transcript_df["combined_confidence_per_emotion"] = combined_predictions
        transcript_df["most_confident_emotion"] = most_confident_emotions

        # Save the updated DataFrame to CSV
        combined_output_path = (
            "./data/updated_transcription_with_combined_predictions.csv"
        )
        transcript_df.to_csv(combined_output_path, index=False)

        # Notify the user
        st.success(f"Combined predictions saved to {combined_output_path}")

        # Print average confidence scores for all emotions
        avg_confidence_scores = (
            transcript_df["combined_confidence_per_emotion"]
            .apply(pd.Series)
            .mean()
        )
        st.write("Average Confidence Scores:")
        for label, score in avg_confidence_scores.items():
            st.write(f"{label.capitalize()}: {score:.2f}")


if __name__ == "__main__":
    render()
