# import streamlit as st
# import os
# from PIL import Image
# import tensorflow as tf
# from tensorflow.keras.models import load_model
# import numpy as np
# import pandas as pd
# from tensorflow.keras.preprocessing.image import load_img, img_to_array
# from transformers import RobertaTokenizer, RobertaForSequenceClassification
# import torch
# import logging
# from lime.lime_image import LimeImageExplainer
# from skimage.segmentation import slic
# import matplotlib.pyplot as plt
# from io import BytesIO

# logging.basicConfig(
#     filename="app_logs.log",
#     level=logging.INFO,
#     format="%(asctime)s - %(levelname)s - %(message)s",
# )

# # Define class labels
# CLASS_LABELS = ['Anger', 'Disgust', 'Fear', 'Happy', 'Neutral', 'Sadness', "Surprise"]

# # Function to preprocess an image
# def preprocess_image(image_path, target_size=(48, 48)):
#     """
#     Preprocess an image for emotion detection.

#     Parameters:
#         image_path (str): Path to the input image.
#         target_size (tuple): Desired size of the image (default is (48, 48)).

#     Returns:
#         np.ndarray: Preprocessed image array with dimensions (1, 48, 48, 1).
#     """
#     if not os.path.exists(image_path):
#         logging.error(f"Image path does not exist: {image_path}")
#         raise FileNotFoundError("Provided image file does not exist.")
#     if not image_path.lower().endswith(('.png', '.jpg', '.jpeg')):
#         logging.error(f"Invalid image format: {image_path}")
#         raise ValueError("Image must be in PNG, JPG, or JPEG format.")

#     img = load_img(image_path, color_mode='grayscale', target_size=target_size)  # Convert to grayscale
#     img_array = img_to_array(img) / 255.0  # Normalize pixel values
#     return img_array[np.newaxis, ..., np.newaxis]  # Add batch and channel dimensions

# # Function to load emotion detection model
# def load_emotion_model(model_path):
#     """
#     Load the emotion detection model from a file.

#     Parameters:
#         model_path (str): Path to the pre-trained emotion detection model.

#     Returns:
#         keras.Model: Loaded model instance.

#     Raises:
#         Exception: If the model cannot be loaded.
#     """

#     try:
#         model = load_model(model_path)
#         print("Emotion Model loaded successfully!")
#         return model
#     except Exception as e:
#         print(f"Error loading emotion model: {e}")
#         return None

# # Predict emotions and calculate confidence scores from image
# def predict_emotion(model, image_path):
#     """
#     Predict the emotion from an input image.

#     Parameters:
#         model (keras.Model): Pre-trained emotion detection model.
#         image_path (str): Path to the input image.

#     Returns:
#         tuple:
#             - str: Predicted emotion label.
#             - np.ndarray: Confidence scores for each emotion class.
#     """

#     img = preprocess_image(image_path)
#     predictions = model.predict(img)
#     confidence_scores = predictions[0]
#     predicted_class = confidence_scores.argmax()
#     predicted_label = CLASS_LABELS[predicted_class]
#     logging.info(f"Prediction successful: {predicted_label} with scores {confidence_scores}")
#     return predicted_label, confidence_scores

# # LIME and transformer-based sentiment prediction from text
# def lime_predict(text_list, tokenizer, model):
#     """
#     Predict sentiment for a list of texts using a transformer-based model.

#     Parameters:
#         text_list (list): List of input text strings.
#         tokenizer (PreTrainedTokenizer): Tokenizer for the transformer model.
#         model (PreTrainedModel): Pre-trained transformer-based sentiment model.

#     Returns:
#         np.ndarray: Probability scores for each sentiment class.
#     """

#     inputs = tokenizer(text_list, padding=True, truncation=True, return_tensors="pt", max_length=512)
#     with torch.no_grad():
#         outputs = model(**inputs)
#         logits = outputs.logits
#         probabilities = torch.nn.functional.softmax(logits, dim=-1)
#     return probabilities.numpy()

# # Combine predictions from text and image
# def combine_emotion_predictions(image_label, image_confidences, text_confidences, threshold=0.5):
#     """
#     Combine emotion predictions from image and text sources.

#     Parameters:
#         image_label (str): Emotion label predicted from the image.
#         image_confidences (np.ndarray): Confidence scores from the image model.
#         text_confidences (dict): Confidence scores from text prediction.
#         threshold (float): Confidence threshold for combining predictions (default is 0.5).

#     Returns:
#         tuple:
#             - dict: Combined confidence scores for each emotion.
#             - str: Most confident emotion label.
#     """

#     label_mapping = {
#         'anger': 0, 'disgust': 1, 'fear': 2,
#         'happiness': 3, 'sadness': 4, 'surprise': 5, 'neutral': 6
#     }
#     CLASS_LABELS = list(label_mapping.keys())

#     combined_confidence_scores = {}
#     most_confident_emotion = None
#     highest_combined_score = 0

#     for label in CLASS_LABELS:
#         image_confidence = image_confidences[label_mapping[label]]
#         text_confidence = text_confidences.get(label, 0.0)

#         # Rule 1: Trust the model with the higher confidence score if above the threshold
#         if image_confidence > threshold and text_confidence > threshold:
#             # Rule 2: Prioritize certain emotions in case of disagreement
#             if image_label != label:
#                 priority_emotions = ['sadness', 'happiness', 'fear']
#                 if label in priority_emotions:
#                     final_score = text_confidence
#                 else:
#                     final_score = image_confidence
#             else:
#                 final_score = max(image_confidence, text_confidence)
#         elif image_confidence > threshold:
#             final_score = image_confidence
#         elif text_confidence > threshold:
#             final_score = text_confidence
#         else:
#             # Rule 3: Fallback to weighted combination
#             final_score = 0.7 * image_confidence + 0.3 * text_confidence

#         combined_confidence_scores[label] = final_score

#         # Track the most confident emotion
#         if final_score > highest_combined_score:
#             highest_combined_score = final_score
#             most_confident_emotion = label

#     return combined_confidence_scores, most_confident_emotion

# # Function to get the screenshot path using absolute path
# def get_screenshot_path(videoname, video_time):
#     """
#     Generate the path to a screenshot based on video name and timestamp.

#     Parameters:
#         videoname (str): Name of the video file.
#         video_time (float): Timestamp of the video.

#     Returns:
#         str: Absolute path to the screenshot.
#     """
#     screenshots_directory = r"C:/Users/neilr/Documents/BUAS year 3/Block A/Test/streamlit/temp/screenshots"
#     screenshot_filename = f"{videoname}_{video_time:.2f}.png"
#     screenshot_path = os.path.join(screenshots_directory, screenshot_filename)
#     print(f"Generated screenshot path: {screenshot_path}")  # Log the screenshot path
#     return screenshot_path

# # Convert grayscale to 3-channel grayscale for LIME
# def convert_to_three_channel(image):
#     return np.stack((image.squeeze(),) * 3, axis=-1)

# # Segmentation function for LIME
# def segmentation_fn(image):
#     segments = slic(image, n_segments=50, compactness=10, sigma=1)
#     return segments

# # Corrected prediction function for LIME
# def predict_fn(images, model):
#     """
#     Predict using the model and prepare the images for compatibility with the model.
#     Parameters:
#         images (np.ndarray): Batch of images in LIME format (BCHW).
#         model (tf.keras.Model): Pre-trained emotion detection model.

#     Returns:
#         np.ndarray: Model predictions.
#     """
#     print(f"Original LIME input shape: {images.shape}")  # Debug

#     # Convert BCHW (LIME format) to BHWC (TensorFlow format)
#     single_channel_images = np.array([
#         np.transpose(img, (1, 2, 0))[:, :, :1]  # Convert to (H, W, 1)
#         for img in images
#     ])
#     print(f"Processed input shape for model: {single_channel_images.shape}")  # Debug

#     # Ensure dtype is float32
#     single_channel_images = single_channel_images.astype(np.float32)

#     print(f"Shape before model.predict: {single_channel_images.shape}")
#     predictions = model.predict(single_channel_images)
#     print(f"Predictions shape: {predictions.shape}")

#     return predictions


# def render():
#     st.title("Emotion and Sentiment Prediction")

#     # Add page description using Markdown
#     st.markdown("""

#     This page offers the following functionalities:
#     1. **Image-Based Emotion Prediction**:
#         - Upload a transcript file.
#         - View screenshots corresponding to specific times in the video.
#         - Predict emotions from screenshots using a deep learning model.

#     2. **Text-Based Sentiment Prediction**:
#         - Predict sentiment from transcript sentences using a transformer-based model (Roberta).

#     3. **Combine Image and Text Predictions**:
#         - Combine predictions from both modalities to infer the most confident emotions.
#     """, unsafe_allow_html=True)


#     # Image-based Emotion Prediction from screenshots
#     st.header("Emotion Prediction from Image (Screenshot)")

#     # Load transcript and show clickable sentences
#     transcript_file = st.file_uploader("Upload a Transcript File", type=["csv"])
#     transcript_df = None
#     if transcript_df is not None:
#         if "text" not in transcript_df.columns or "video_time" not in transcript_df.columns:
#             st.error("Transcript file must contain 'text' and 'video_time' columns.")
#             return
#     if transcript_file:
#         transcript_path = os.path.join("data", "uploaded_transcripts", transcript_file.name)
#         os.makedirs(os.path.dirname(transcript_path), exist_ok=True)
#         with open(transcript_path, "wb") as f:
#             f.write(transcript_file.getbuffer())

#         # Read the transcript
#         transcript_df = pd.read_csv(transcript_path)
#         transcript_df['text'] = transcript_df['text'].fillna("").astype(str)

#         # Show sentences and allow user to click to choose one
#         sentence_index = st.selectbox('Select a sentence:', transcript_df.index, format_func=lambda x: transcript_df.loc[x, 'text'])
#         selected_row = transcript_df.loc[sentence_index]

#         st.write(f"**Selected Sentence:** {selected_row['text']}")
#         video_time = selected_row['video_time']

#         # Display the screenshot for the chosen time
#         videoname = 'Recording 2025-01-14 210446'  # Placeholder: You should load or pass the actual video name
#         screenshot_path = get_screenshot_path(videoname, video_time)

#         if os.path.exists(screenshot_path):
#             img = Image.open(screenshot_path)
#             st.image(img, caption="Corresponding Screenshot", use_column_width=True)

#             # Run Emotion Prediction and LIME Explanation
#             try:
#                 model_path = './models/emotion_detection_model_5.h5'
#                 model = load_emotion_model(model_path)
#                 if model:
#                     # Predict Emotion
#                     image_label, image_confidence = predict_emotion(model, screenshot_path)

#                     # LIME Analysis
#                     explainer = LimeImageExplainer()
#                     preprocessed_image = preprocess_image(screenshot_path)[0]  # Remove batch dimension
#                     three_channel_image = convert_to_three_channel(preprocessed_image)

#                     try:
#                         explanation = explainer.explain_instance(
#                             image=three_channel_image,  # Pass the processed three-channel grayscale image
#                             classifier_fn=lambda x: predict_fn(x, model),  # Use the corrected prediction function
#                             top_labels=1,  # Focus on the top label
#                             hide_color=0,  # Use a black background for hidden pixels
#                             num_samples=500,  # Reduce sample size for speed optimization
#                             segmentation_fn=segmentation_fn  # Use the custom segmentation function
#                         )
#                     except Exception as e:
#                         st.error(f"LIME explanation failed: {e}")
#                         return

#                     print("LIME explanation generated successfully.")

#                     # Extract the top label
#                     top_label = explanation.top_labels[0]

#                     # Generate explanation mask
#                     temp, mask = explanation.get_image_and_mask(
#                         label=top_label,
#                         positive_only=False,  # Highlight both positive and negative features
#                         num_features=10,  # Adjust to control feature granularity
#                         hide_rest=False  # Show all features
#                     )

#                     # Display LIME results alongside the original image
#                     fig, ax = plt.subplots(1, 2, figsize=(12, 6))

#                     # Original image
#                     ax[0].imshow(three_channel_image / 255.0)  # Normalize pixel values for display
#                     ax[0].set_title("Original Image")
#                     ax[0].axis("off")

#                     # Explanation mask
#                     ax[1].imshow(three_channel_image / 255.0, alpha=1.0)  # Original image as background
#                     ax[1].imshow(mask, cmap="jet", alpha=0.5)  # Overlay LIME mask
#                     ax[1].set_title(f"LIME Explanation: {CLASS_LABELS[top_label]}")
#                     ax[1].axis("off")

#                     # Convert the matplotlib plot to a Streamlit-compatible image
#                     buf = BytesIO()
#                     plt.savefig(buf, format="png")
#                     buf.seek(0)
#                     st.image(buf, caption="LIME Explanation Overlay", use_column_width=True)
#                     buf.close()


#                 else:
#                     st.error("Failed to load emotion model.")
#             except Exception as e:
#                 st.error(f"Error in emotion prediction or LIME explanation: {e}")
#         else:
#             st.error(f"Screenshots not found at: {screenshot_path}")

#     # Sentiment Prediction from Text Transcript
#     st.header("Average: sentiment Prediction from Transcript Text")
#     tokenizer = RobertaTokenizer.from_pretrained('roberta-base')
#     model = RobertaForSequenceClassification.from_pretrained("./models/roberta_multi_model_v6", from_tf=True)
#     model = load_emotion_model('./models/emotion_detection_model_5.h5')
#     print(model.summary())
#     model.eval()

#     if transcript_df is not None:
#         # Predict sentiment for the selected sentence
#         sentence_text = selected_row['text']
#         inputs = tokenizer([sentence_text], padding=True, truncation=True, return_tensors="pt", max_length=512)
#         with torch.no_grad():
#             outputs = model(**inputs)
#             logits = outputs.logits
#             probabilities = torch.nn.functional.softmax(logits, dim=-1)

#         sentiment_label = ['anger', 'disgust', 'fear', 'happy', 'neutral', 'sadness', 'surprise']
#         sentiment_score = probabilities[0].numpy()
#         predicted_sentiment = sentiment_label[np.argmax(sentiment_score)]

#         st.write(f"Predicted Sentiment from Sentence: {predicted_sentiment.capitalize()}")
#         for label, score in zip(sentiment_label, sentiment_score):
#             st.write(f"{label.capitalize()}: {score:.2f}")

#     # Combination of Predictions
#     st.header("Combination of Image and Text Emotion Predictions")
#     if image_label and image_confidence is not None and transcript_df is not None:
#         combined_predictions = []
#         most_confident_emotions = []

#         for _, row in transcript_df.iterrows():
#             combined_prediction, most_confident_emotion = combine_emotion_predictions(
#                 image_label, image_confidence, {}  # Empty as no structure is currently set for text_confidences
#             )
#             combined_predictions.append(combined_prediction)
#             most_confident_emotions.append(most_confident_emotion)

#         transcript_df['combined_confidence_per_emotion'] = combined_predictions
#         transcript_df['most_confident_emotion'] = most_confident_emotions
#         combined_output_path = './data/updated_transcription_with_combined_predictions.csv'
#         transcript_df.to_csv(combined_output_path, index=False)
#         st.success(f"Combined predictions saved to {combined_output_path}")

#         # Print average confidence scores for all emotions
#         avg_confidence_scores = transcript_df['combined_confidence_per_emotion'].apply(pd.Series).mean()
#         st.write("Average Confidence Scores:")
#         for label, score in avg_confidence_scores.items():
#             st.write(f"{label.capitalize()}: {score:.2f}")

# # Calling the render function to display the interface
# if __name__ == "__main__":
#    render()

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tensorflow as tf
import torch
from lime import lime_image
from lime.lime_text import LimeTextExplainer
from PIL import Image
from skimage.segmentation import mark_boundaries
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array, load_img
from transformers import RobertaForSequenceClassification, RobertaTokenizer

##############################################################################################################################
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


# Function to preprocess an image
def preprocess_image(image_path, target_size=(48, 48)):
    """
    Preprocess an image for emotion detection.

    Parameters:
        image_path (str): Path to the input image.
        target_size (tuple): Desired size of the image (default is (48, 48)).

    Returns:
        np.ndarray: Preprocessed image array with dimensions (1, 48, 48, 1).
    """

    img = load_img(
        image_path, color_mode="grayscale", target_size=target_size
    )  # Convert to grayscale
    img_array = img_to_array(img) / 255.0  # Normalize pixel values
    return img_array[
        np.newaxis, ..., np.newaxis
    ]  # Add batch and channel dimensions


# Function to load emotion detection model
def load_emotion_model(model_path):
    """
    Load the emotion detection model from a file.

    Parameters:
        model_path (str): Path to the pre-trained emotion detection model.

    Returns:
        keras.Model: Loaded model instance.

    Raises:
        Exception: If the model cannot be loaded.
    """

    try:
        model = load_model(model_path)
        print("Emotion Model loaded successfully!")
        return model
    except Exception as e:
        print(f"Error loading emotion model: {e}")
        return None


# Predict emotions and calculate confidence scores from image
def predict_emotion(model, image_path):
    """
    Predict the emotion from an input image.

    Parameters:
        model (keras.Model): Pre-trained emotion detection model.
        image_path (str): Path to the input image.

    Returns:
        tuple:
            - str: Predicted emotion label.
            - np.ndarray: Confidence scores for each emotion class.
    """

    img = preprocess_image(image_path)
    predictions = model.predict(img)
    confidence_scores = predictions[0]
    predicted_class = confidence_scores.argmax()
    predicted_label = CLASS_LABELS[predicted_class]
    return predicted_label, confidence_scores


# LIME and transformer-based sentiment prediction from text
def lime_predict(text_list, tokenizer, model):
    """
    Predict sentiment for a list of texts using a transformer-based model.

    Parameters:
        text_list (list): List of input text strings.
        tokenizer (PreTrainedTokenizer): Tokenizer for the transformer model.
        model (PreTrainedModel): Pre-trained transformer-based sentiment model.

    Returns:
        np.ndarray: Probability scores for each sentiment class.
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


# Combine predictions from text and image
def combine_emotion_predictions(
    image_label, image_confidences, text_confidences, threshold=0.5
):
    """
    Combine emotion predictions from image and text sources.

    Parameters:
        image_label (str): Emotion label predicted from the image.
        image_confidences (np.ndarray): Confidence scores from the image model.
        text_confidences (dict): Confidence scores from text prediction.
        threshold (float): Confidence threshold for combining predictions (default is 0.5).

    Returns:
        tuple:
            - dict: Combined confidence scores for each emotion.
            - str: Most confident emotion label.
    """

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

        # Rule 1: Trust the model with the higher confidence score if above the threshold
        if image_confidence > threshold and text_confidence > threshold:
            # Rule 2: Prioritize certain emotions in case of disagreement
            if image_label != label:
                priority_emotions = ["sadness", "happiness", "fear"]
                if label in priority_emotions:
                    final_score = text_confidence
                else:
                    final_score = image_confidence
            else:
                final_score = max(image_confidence, text_confidence)
        elif image_confidence > threshold:
            final_score = image_confidence
        elif text_confidence > threshold:
            final_score = text_confidence
        else:
            # Rule 3: Fallback to weighted combination
            final_score = 0.7 * image_confidence + 0.3 * text_confidence

        combined_confidence_scores[label] = final_score

        # Track the most confident emotion
        if final_score > highest_combined_score:
            highest_combined_score = final_score
            most_confident_emotion = label

    return combined_confidence_scores, most_confident_emotion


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
    screenshots_directory = r"C:/Users/neilr/Documents/BUAS year 3/Block A/Test/streamlit/temp/screenshots"
    screenshot_filename = f"{videoname}_{video_time:.2f}.png"
    screenshot_path = os.path.join(screenshots_directory, screenshot_filename)
    print(
        f"Generated screenshot path: {screenshot_path}"
    )  # Log the screenshot path
    return screenshot_path


def preprocess_image_for_lime(image_path, target_size=(48, 48)):
    # Load the image in RGB (even if it was grayscale initially)
    img = load_img(image_path, target_size=target_size)
    img_array = img_to_array(img) / 255.0  # Normalize to [0,1]
    return img_array


def get_lime_explanation(screenshot_path, model, class_labels):
    """
    Generate LIME explanation for an image prediction.
    This function should return the path to the LIME explanation image.
    """
    try:
        # Initialize LIME Image Explainer
        explainer = lime_image.LimeImageExplainer()

        # Load the image and preprocess it for the model
        img = Image.open(screenshot_path)
        img_array = np.array(img)

        # Explain the prediction using LIME
        explanation = explainer.explain_instance(
            img_array, model.predict_proba, top_labels=1, num_samples=1000
        )

        # Generate path for the explanation image
        lime_image_path = "./lime_explanation.png"
        lime_image, mask = explanation.get_image_and_mask(
            explanation.top_labels[0],
            positive_only=True,
            num_features=5,
            hide_rest=False,
        )

        # Save the explanation as an image
        plt.imsave(lime_image_path, lime_image)

        return lime_image_path
    except Exception as e:
        # Log the exception if LIME explanation generation fails
        print(f"Error generating LIME explanation: {str(e)}")
        return None


# Function for LIME explanation for sentiment prediction
def lime_explain_sentiment(text, tokenizer, model, class_labels):
    """
    Generates a LIME explanation for a single sentiment prediction based on text input.

    Parameters:
        text (str): The input text to be analyzed.
        tokenizer: The tokenizer for the transformer model.
        model: The transformer model for sentiment prediction.
        class_labels (list): List of sentiment labels.

    Returns:
        str: Path to the generated LIME explanation image.
    """
    # Create a LIME explainer instance
    explainer = LimeTextExplainer(class_names=class_labels)

    # Corrected tokenization approach:
    tokens = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=512,
    )

    # Define a prediction function for LIME, which outputs probabilities
    def predict_fn(inputs):
        # Convert inputs dictionary into tensors if needed
        if isinstance(inputs, dict):
            inputs = {
                key: torch.tensor(value).to(
                    torch.device(
                        "cuda" if torch.cuda.is_available() else "cpu"
                    )
                )
                for key, value in inputs.items()
            }
        else:
            inputs = torch.tensor(inputs).to(
                torch.device("cuda" if torch.cuda.is_available() else "cpu")
            )

        with torch.no_grad():
            outputs = model(**inputs)
            logits = outputs.logits
            probabilities = torch.nn.functional.softmax(logits, dim=-1)
            return (
                probabilities.cpu().numpy()
            )  # Ensure it's converted to CPU and compatible with numpy

    # Generate LIME explanation for the input text
    explanation = explainer.explain_instance(
        text, predict_fn, num_features=10, top_labels=1
    )

    # Visualize the explanation and save it
    lime_image_path = "./lime_explanation.png"
    explanation.show_in_notebook(text=True)
    explanation.save_to_file(lime_image_path)

    return lime_image_path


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

    # Load transcript and show clickable sentences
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

        # Read the transcript
        transcript_df = pd.read_csv(transcript_path)
        transcript_df["text"] = transcript_df["text"].fillna("").astype(str)

        # Show sentences and allow user to click to choose one
        sentence_index = st.selectbox(
            "Select a sentence:",
            transcript_df.index,
            format_func=lambda x: transcript_df.loc[x, "text"],
        )
        selected_row = transcript_df.loc[sentence_index]

        st.write(f"**Selected Sentence:** {selected_row['text']}")
        video_time = selected_row["video_time"]

        # Display the screenshot for the chosen time
        videoname = "Recording 2025-01-14 210446"  # Placeholder: You should load or pass the actual video name
        screenshot_path = get_screenshot_path(videoname, video_time)

        # Add LIME explanation in image prediction section
        if os.path.exists(screenshot_path):
            img = Image.open(screenshot_path)
            st.image(
                img,
                caption="Corresponding Screenshot",
                use_container_width=True,
            )

            try:
                model_path = "./models/emotion_detection_model_5.h5"
                model = load_emotion_model(model_path)
                if model:
                    image_label, image_confidence = predict_emotion(
                        model, screenshot_path
                    )

                    st.success(f"Predicted Emotion from Image: {image_label}")
                    st.write("Confidence Scores from Image:")
                    for label, score in zip(CLASS_LABELS, image_confidence):
                        st.write(f"{label}: {score:.2f}")

                    # Generate LIME explanation
                    lime_path = get_lime_explanation(
                        screenshot_path, model, CLASS_LABELS
                    )

                    if lime_path and os.path.exists(lime_path):
                        st.image(
                            lime_path,
                            caption="LIME Explanation",
                            use_container_width=True,
                        )
                    else:
                        st.error(
                            f"LIME explanation generation failed or path is invalid."
                        )
                else:
                    st.error("Failed to load emotion model.")
            except Exception as e:
                st.error(
                    f"Error in emotion prediction or LIME explanation: {e}"
                )
        else:
            st.error(f"Screenshot not found at {screenshot_path}.")

    # Sentiment Prediction from Text Transcript
    st.header(
        "Sentiment Prediction from Transcript Text (with LIME Explanation)"
    )

    tokenizer = RobertaTokenizer.from_pretrained("roberta-base")
    model = RobertaForSequenceClassification.from_pretrained(
        "./models/roberta_multi_model_v6", from_tf=True
    )
    model.eval()

    if transcript_df is not None:
        # Predict sentiment for the selected sentence
        sentence_text = selected_row["text"]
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

        # Display the predicted sentiment and probability scores
        st.write(
            f"Predicted Sentiment from Sentence: {predicted_sentiment.capitalize()}"
        )
        for label, score in zip(sentiment_label, sentiment_score):
            st.write(f"{label.capitalize()}: {score:.2f}")

        # Get LIME explanation for sentiment prediction
        lime_image_path = lime_explain_sentiment(
            sentence_text, tokenizer, model, sentiment_label
        )

        if os.path.exists(lime_image_path):
            st.image(
                lime_image_path,
                caption="LIME Explanation for Sentiment",
                use_container_width=True,
            )
        else:
            st.error(f"LIME explanation generation failed or path is invalid.")

    # Combination of Predictions
    st.header("Combination of Image and Text Emotion Predictions")
    if (
        image_label
        and image_confidence is not None
        and transcript_df is not None
    ):
        combined_predictions = []
        most_confident_emotions = []

        for _, row in transcript_df.iterrows():
            combined_prediction, most_confident_emotion = (
                combine_emotion_predictions(
                    image_label,
                    image_confidence,
                    {},  # Empty as no structure is currently set for text_confidences
                )
            )
            combined_predictions.append(combined_prediction)
            most_confident_emotions.append(most_confident_emotion)

        transcript_df["combined_confidence_per_emotion"] = combined_predictions
        transcript_df["most_confident_emotion"] = most_confident_emotions
        combined_output_path = (
            "./data/updated_transcription_with_combined_predictions.csv"
        )
        transcript_df.to_csv(combined_output_path, index=False)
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


# Calling the render function to display the interface
if __name__ == "__main__":
    render()
#############################################################################################################################################
# import streamlit as st
# import os
# from PIL import Image
# import numpy as np
# import pandas as pd
# import tensorflow as tf
# from tensorflow.keras.preprocessing.image import load_img, img_to_array
# from transformers import RobertaTokenizer, RobertaForSequenceClassification
# import torch
# from lime import lime_image
# from lime.lime_text import LimeTextExplainer

# # Define class labels
# CLASS_LABELS = ['Anger', 'Disgust', 'Fear', 'Happy', 'Neutral', 'Sadness', "Surprise"]

# # Function to preprocess an RGB image
# def preprocess_image(image_path, target_size=(48, 48)):
#     img = load_img(image_path, color_mode='rgb', target_size=target_size)  # Convert to RGB
#     img_array = img_to_array(img) / 255.0  # Normalize pixel values
#     return img_array[np.newaxis, ...]  # Add batch dimension

# # Function to load emotion detection model
# def load_emotion_model(model_path):
#     try:
#         model = tf.keras.models.load_model(model_path)
#         print("Emotion Model loaded successfully!")
#         return model
#     except Exception as e:
#         print(f"Error loading emotion model: {e}")
#         return None

# # Function to generate the image explanation using LIME
# def explain_image_prediction(model, image_path):
#     img = preprocess_image(image_path)

#     explainer = lime_image.LimeImageExplainer()
#     explanation = explainer.explain_instance(img[0], model.predict, top_labels=5, hide_color=0, num_samples=1000)

#     # Display the explanation for the top predicted class
#     temp, mask = explanation.get_image_and_mask(0, positive_only=True, num_features=5, hide_rest=True)
#     return temp, mask, explanation

# # Function to run Emotion Prediction on the image
# def predict_emotion(model, image_path):
#     img = preprocess_image(image_path)
#     predictions = model.predict(img)
#     confidence_scores = predictions[0]
#     predicted_class = confidence_scores.argmax()
#     predicted_label = CLASS_LABELS[predicted_class]
#     return predicted_label, confidence_scores

# # Define a prediction function for LIME
# def lime_predict(text_list):

#     tokenizer = RobertaTokenizer.from_pretrained('roberta-base')
#     model_path = "./models/roberta_multi_model_v6"
#     model_sentiment = RobertaForSequenceClassification.from_pretrained(model_path, from_tf=True)

#     inputs = tokenizer(text_list, padding=True, truncation=True, return_tensors="pt", max_length=512)
#     with torch.no_grad():
#         outputs = model_sentiment(**inputs)
#         logits = outputs.logits
#         probabilities = torch.nn.functional.softmax(logits, dim=-1)
#     return probabilities.numpy()

# # Function to generate explanations for text using LIME
# def explain_text_prediction(text, model, tokenizer):
#     explainer = LimeTextExplainer(class_names=CLASS_LABELS)
#     explanation = explainer.explain_instance(text, lime_predict, num_features=10, top_labels=1)
#     return explanation

# def predict_sentiment(text, tokenizer, model):
#     inputs = tokenizer([text], padding=True, truncation=True, return_tensors="pt", max_length=512)
#     with torch.no_grad():
#         outputs = model(**inputs)
#         logits = outputs.logits
#         probabilities = torch.nn.functional.softmax(logits, dim=-1)

#     return probabilities.numpy()

# # Combine predictions from text and image
# def combine_emotion_predictions(image_label, image_confidences, text_confidences, threshold=0.5):
#     label_mapping = {
#         'anger': 0, 'disgust': 1, 'fear': 2,
#         'happiness': 3, 'sadness': 4, 'surprise': 5, 'neutral': 6
#     }
#     CLASS_LABELS = list(label_mapping.keys())

#     combined_confidence_scores = {}
#     most_confident_emotion = None
#     highest_combined_score = 0

#     for label in CLASS_LABELS:
#         image_confidence = image_confidences[label_mapping[label]]
#         text_confidence = text_confidences.get(label, 0.0)

#         if image_confidence > threshold and text_confidence > threshold:
#             if image_label != label:
#                 priority_emotions = ['sadness', 'happiness', 'fear']
#                 if label in priority_emotions:
#                     final_score = text_confidence
#                 else:
#                     final_score = image_confidence
#             else:
#                 final_score = max(image_confidence, text_confidence)
#         elif image_confidence > threshold:
#             final_score = image_confidence
#         elif text_confidence > threshold:
#             final_score = text_confidence
#         else:
#             final_score = 0.7 * image_confidence + 0.3 * text_confidence

#         combined_confidence_scores[label] = final_score

#         if final_score > highest_combined_score:
#             highest_combined_score = final_score
#             most_confident_emotion = label

#     return combined_confidence_scores, most_confident_emotion

# # Function to get the screenshot path using absolute path
# def get_screenshot_path(videoname, video_time):
#     screenshots_directory = r"C:/Users/neilr/Documents/BUAS year 3/Block A/Test/streamlit/temp/screenshots"
#     screenshot_filename = f"{videoname}_{video_time:.2f}.png"
#     screenshot_path = os.path.join(screenshots_directory, screenshot_filename)
#     print(f"Generated screenshot path: {screenshot_path}")
#     return screenshot_path

# def render():
#     st.title("Emotion and Sentiment Prediction")

#     st.header("Emotion Prediction from Image (Screenshot)")

#     # Upload transcript file
#     transcript_file = st.file_uploader("Upload a Transcript File", type=["csv"])
#     transcript_df = None
#     if transcript_file:
#         transcript_path = os.path.join("data", "uploaded_transcripts", transcript_file.name)
#         os.makedirs(os.path.dirname(transcript_path), exist_ok=True)
#         with open(transcript_path, "wb") as f:
#             f.write(transcript_file.getbuffer())

#         transcript_df = pd.read_csv(transcript_path)
#         transcript_df['text'] = transcript_df['text'].fillna("").astype(str)

#         sentence_index = st.selectbox('Select a sentence:', transcript_df.index, format_func=lambda x: transcript_df.loc[x, 'text'])
#         selected_row = transcript_df.loc[sentence_index]

#         st.write(f"**Selected Sentence:** {selected_row['text']}")
#         video_time = selected_row['video_time']

#         videoname = 'Recording 2025-01-14 210446'
#         screenshot_path = get_screenshot_path(videoname, video_time)

#         if os.path.exists(screenshot_path):
#             img = Image.open(screenshot_path)
#             st.image(img, caption="Corresponding Screenshot", use_container_width=True)
#             try:
#                 model_path = './models/emotion_detection_model_5.h5'
#                 model = load_emotion_model(model_path)
#                 if model:
#                     image_label, image_confidence = predict_emotion(model, screenshot_path)
#                     st.success(f"Predicted Emotion from Image: {image_label}")
#                     st.write("Confidence Scores from Image:")
#                     for label, score in zip(CLASS_LABELS, image_confidence):
#                         st.write(f"{label}: {score:.2f}")

#                     explanation_img, mask, explanation = explain_image_prediction(model, screenshot_path)
#                     st.image(explanation_img, caption="LIME Explanation (Image)", use_container_width=True)
#                 else:
#                     st.error("Failed to load emotion model.")
#             except Exception as e:
#                 st.error(f"Error in emotion prediction: {e}")
#         else:
#             st.error(f"Screenshots not found at: {screenshot_path}")

#     st.header("Sentiment Prediction from Transcript Text")
#     tokenizer = RobertaTokenizer.from_pretrained('roberta-base')
#     sentiment_model = RobertaForSequenceClassification.from_pretrained("./models/roberta_multi_model_v6", from_tf=True)
#     sentiment_model.eval()

#     if transcript_df is not None:
#         sentence_text = selected_row['text']
#         sentiment_probabilities = predict_sentiment(sentence_text, tokenizer, sentiment_model)
#         sentiment_label = ['anger', 'disgust', 'fear', 'happy', 'neutral', 'sadness', 'surprise']
#         sentiment_score = sentiment_probabilities[0]
#         predicted_sentiment = sentiment_label[np.argmax(sentiment_score)]
#         st.write(f"Predicted Sentiment from Sentence: {predicted_sentiment.capitalize()}")

#         explanation_text = explain_text_prediction(sentence_text, sentiment_model, tokenizer)
#         explanation_text.as_pyplot_figure()

#     st.header("Combination of Image and Text Emotion Predictions")
#     if transcript_df is not None and 'text' in selected_row:
#         combined_predictions, most_confident_emotion = combine_emotion_predictions(
#             None, None, {}  # Update with combined logic if needed
#         )

#         st.write(f"Most Confident Emotion: {most_confident_emotion}")
#         st.write("Combined Confidence Scores for all emotions:")
#         for label, score in combined_predictions.items():
#             st.write(f"{label.capitalize()}: {score:.2f}")

# if __name__ == "__main__":
#     render()
