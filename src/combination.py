import numpy as np
import pandas as pd
import torch
from lime.lime_text import LimeTextExplainer
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array, load_img
from transformers import RobertaForSequenceClassification, RobertaTokenizer


def load_facial_emotion_model(model_path):
    """
    Load a pretrained facial emotion detection model.

    Args:
        model_path (str): Path to the saved facial emotion model (.h5 file).

    Returns:
        keras.Model: Loaded model.
    """
    model = load_model(model_path)
    print("Facial emotion model loaded successfully!")
    return model


def preprocess_image(image_path, target_size=(48, 48)):
    """
    Preprocess an image for prediction by converting to grayscale, resizing, and normalizing.

    Args:
        image_path (str): Path to the image file.
        target_size (tuple): Target size for resizing the image.

    Returns:
        numpy.ndarray: Preprocessed image array.
    """
    img = load_img(
        image_path, color_mode="grayscale", target_size=target_size
    )  # Convert to grayscale
    img_array = img_to_array(img) / 255.0  # Normalize pixel values
    return img_array[
        np.newaxis, ..., np.newaxis
    ]  # Add batch and channel dimensions


def predict_emotion(model, image_path, class_labels):
    """
    Predict emotions from an image using a pretrained model.

    Args:
        model (keras.Model): Loaded facial emotion model.
        image_path (str): Path to the image file.
        class_labels (list): List of class labels.

    Returns:
        tuple: Predicted label and confidence scores.
    """
    img = preprocess_image(image_path)
    predictions = model.predict(img)
    confidence_scores = predictions[0]
    predicted_class = confidence_scores.argmax()
    predicted_label = class_labels[predicted_class]
    return predicted_label, confidence_scores


def load_sentiment_model_and_tokenizer(model_path):
    """
    Load a pretrained sentiment analysis model and tokenizer.

    Args:
        model_path (str): Path to the saved sentiment model.

    Returns:
        tuple: Loaded model and tokenizer.
    """
    tokenizer = RobertaTokenizer.from_pretrained("roberta-base")
    model = RobertaForSequenceClassification.from_pretrained(
        model_path, from_tf=True
    )
    model.eval()
    print("Sentiment analysis model loaded successfully!")
    return model, tokenizer


def lime_predict(model, tokenizer, text_list):
    """
    Perform prediction using LIME with a pretrained sentiment model.

    Args:
        model (transformers.PreTrainedModel): Loaded sentiment model.
        tokenizer (transformers.PreTrainedTokenizer): Tokenizer for the sentiment model.
        text_list (list): List of text samples to analyze.

    Returns:
        numpy.ndarray: Array of prediction probabilities.
    """
    inputs = tokenizer(
        text_list,
        padding=True,
        truncation=True,
        return_tensors="pt",
        max_length=512,
    )
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probabilities = torch.nn.functional.softmax(logits, dim=-1)
    return probabilities.numpy()


def combine_predictions(
    facial_confidences, text_confidences, weights=(0.6, 0.4)
):
    """
    Combine predictions from facial and text-based emotion models.

    Args:
        facial_confidences (list): Confidence scores from facial emotion model.
        text_confidences (list): Confidence scores from text-based model.
        weights (tuple): Weights for combining confidences.

    Returns:
        tuple: Final predicted label and combined confidence scores.
    """
    facial_confidences = np.array(facial_confidences) / np.sum(
        facial_confidences
    )
    text_confidences = np.array(text_confidences) / np.sum(text_confidences)
    combined_confidences = (
        weights[0] * facial_confidences + weights[1] * text_confidences
    )
    final_label_idx = combined_confidences.argmax()
    class_labels = [
        "Anger",
        "Disgust",
        "Fear",
        "Happiness",
        "Neutral",
        "Sadness",
        "Surprise",
    ]
    final_emotion = class_labels[final_label_idx]
    return final_emotion, combined_confidences


def decision_fusion(
    image_scores, text_scores, class_labels, confidence_threshold=0.5
):
    """
    Fuse predictions using rule-based decision logic.

    Args:
        image_scores (list): Confidence scores from the image-based model.
        text_scores (list): Confidence scores from the text-based model.
        class_labels (list): List of class labels.
        confidence_threshold (float): Threshold for trusting predictions.

    Returns:
        str: Final fused predicted label.
    """
    image_scores = np.array(image_scores)
    text_scores = np.array(text_scores)

    image_max_idx = image_scores.argmax()
    image_max_score = image_scores[image_max_idx]
    text_max_idx = text_scores.argmax()
    text_max_score = text_scores[text_max_idx]

    image_label = class_labels[image_max_idx]
    text_label = class_labels[text_max_idx]

    # Rule 1: Trust the model with the higher confidence score if above threshold
    if (
        image_max_score > confidence_threshold
        and image_max_score > text_max_score
    ):
        return image_label
    elif (
        text_max_score > confidence_threshold
        and text_max_score > image_max_score
    ):
        return text_label

    # Rule 2: If both scores are above the threshold but disagree, prioritize certain emotions
    if (
        image_max_score > confidence_threshold
        and text_max_score > confidence_threshold
    ):
        priority_order = [
            "Disgust",
            "Sadness",
            "Anger",
            "Fear",
            "Happiness",
            "Surprise",
            "Neutral",
        ]
        if priority_order.index(image_label) < priority_order.index(
            text_label
        ):
            return image_label
        else:
            return text_label

    # Rule 3: If no high-confidence prediction, fallback to combining predictions
    final_label, _ = combine_predictions(
        image_scores, text_scores, weights=(0.6, 0.4)
    )
    return final_label


# Example usage
if __name__ == "__main__":
    CLASS_LABELS = [
        "Anger",
        "Disgust",
        "Fear",
        "Happiness",
        "Neutral",
        "Sadness",
        "Surprise",
    ]

    # Facial Emotion
    facial_model_path = "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Emotion detection/model/emotion_detection_model_5.h5"
    facial_model = load_facial_emotion_model(facial_model_path)
    image_path = "path/to/image.png"
    predicted_label, facial_scores = predict_emotion(
        facial_model, image_path, CLASS_LABELS
    )

    # Sentiment Analysis (Extract sample text from transcription)
    transcription = pd.read_csv(
        "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Sentiment analysis/data/predicted_emotions_2.csv"
    )
    sample_text = transcription["text"].iloc[0]  # Extract first text sample
    sentiment_model_path = "C:/Users/neilr/Documents/BUAS year 2/Block C/Shan/Model/roberta_multi_model_v6"
    sentiment_model, sentiment_tokenizer = load_sentiment_model_and_tokenizer(
        sentiment_model_path
    )
    sentiment_scores = lime_predict(
        sentiment_model, sentiment_tokenizer, [sample_text]
    )[0]

    # Decision Fusion
    final_prediction = decision_fusion(
        facial_scores, sentiment_scores, CLASS_LABELS
    )

    print(f"Final Predicted Emotion: {final_prediction}")
