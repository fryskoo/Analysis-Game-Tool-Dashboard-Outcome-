import numpy as np
import pandas as pd
import torch
from lime.lime_text import LimeTextExplainer
from transformers import RobertaForSequenceClassification, RobertaTokenizer


def lime_predict(text_list, tokenizer, model):
    """
    Generate emotion prediction probabilities using the transformer model.

    :param text_list: List of text inputs for prediction.
    :type text_list: list[str]
    :param tokenizer: Pretrained transformer tokenizer.
    :type tokenizer: transformers.PreTrainedTokenizer
    :param model: Pretrained transformer model for sequence classification.
    :type model: transformers.PreTrainedModel
    :return: Probabilities for each class/emotion.
    :rtype: numpy.ndarray
    :author: Your Name

    **Usage:**

    Tokenize and predict emotion probabilities for given text inputs using a transformer-based model.

    **Example:**

    .. code-block:: python

        probabilities = lime_predict(text_list, tokenizer, model)

    **Details:**

    - Inputs are tokenized using the provided tokenizer with padding and truncation.
    - Model is set to evaluation mode and predictions are returned as softmax probabilities.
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

    # Ensure that the result always has 7 values (add 0 for missing labels)
    prob_array = (
        probabilities.numpy().squeeze()
    )  # Remove batch dimension if needed
    if prob_array.size < 7:
        prob_array = np.concatenate(
            [prob_array, np.zeros(7 - prob_array.size)]
        )

    return prob_array


def add_confidence_per_emotion(
    transcription, tokenizer, model, explainer, label_mapping, id2label
):
    """
    Add per-emotion confidence scores to a transcription dataset using LIME.

    :param transcription: DataFrame containing transcription data.
    :type transcription: pandas.DataFrame
    :param tokenizer: Pretrained transformer tokenizer.
    :type tokenizer: transformers.PreTrainedTokenizer
    :param model: Pretrained transformer model for sequence classification.
    :type model: transformers.PreTrainedModel
    :param explainer: LIME text explainer initialized with class names.
    :type explainer: lime.lime_text.LimeTextExplainer
    :param label_mapping: Dictionary mapping emotion labels to indices.
    :type label_mapping: dict[str, int]
    :param id2label: Dictionary mapping indices to emotion labels.
    :type id2label: dict[int, str]
    :return: Transcription DataFrame updated with per-emotion confidence scores.
    :rtype: pandas.DataFrame
    :author: Your Name

    **Usage:**

    Apply LIME to extract and store per-emotion confidence scores for each row in a transcription dataset.

    **Example:**

    .. code-block:: python

        transcription = add_confidence_per_emotion(transcription, tokenizer, model, explainer, label_mapping, id2label)

    **Details:**

    - LIME is applied to explain predictions for each row in the transcription dataset.
    - Per-emotion confidence scores are stored in the 'confidence_per_emotion' column.
    - Confidence scores are extracted for all labels and stored in JSON-like format.
    """
    confidence_data = []
    for index, row in transcription.iterrows():
        text = row["text"]

        # Skip empty rows
        if not text.strip():
            confidence_data.append(
                {emotion: 0.0 for emotion in label_mapping.keys()}
            )
            continue

        # Explain using LIME
        explanation = explainer.explain_instance(
            text,
            lambda texts: lime_predict(texts, tokenizer, model),
            num_features=10,
            top_labels=len(label_mapping),  # Get all labels
        )

        # Extract LIME probabilities for all emotions
        label_probs = explanation.predict_proba
        row_confidence = {
            id2label[i]: label_probs[i] for i in range(len(label_mapping))
        }
        confidence_data.append(row_confidence)

    # Assign confidence data back to the dataframe
    transcription["confidence_per_emotion"] = confidence_data
    return transcription


def main():
    """
    Main function to annotate transcription dataset with predicted emotions and per-emotion confidence scores.

    :author: Your Name

    **Usage:**

    Execute as the entry point for the script to process the transcription dataset.

    **Details:**

    - Reads transcription data from a CSV file.
    - Applies LIME and model-based predictions to add confidence scores for all emotions.
    - Saves the updated dataset with confidence scores to a new CSV file.
    """
    # Load the transcription CSV file
    transcription_path = "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Sentiment analysis/data/updated_transcription.csv"
    transcription = pd.read_csv(transcription_path)

    # Ensure the 'text' column only contains valid strings
    transcription["text"] = transcription["text"].fillna("").astype(str)

    # Load the tokenizer and model
    tokenizer = RobertaTokenizer.from_pretrained("roberta-base")
    model_path = "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Sentiment analysis/Model/roberta_multi_model_v6"
    model = RobertaForSequenceClassification.from_pretrained(
        model_path, from_tf=True
    )

    # Define label mapping
    label_mapping = {
        "anger": 0,
        "disgust": 1,
        "fear": 2,
        "happiness": 3,
        "sadness": 4,
        "surprise": 5,
        "neutral": 6,
    }
    id2label = {v: k for k, v in label_mapping.items()}

    # Set model to evaluation mode
    model.eval()

    # Initialize the LIME explainer
    explainer = LimeTextExplainer(class_names=list(label_mapping.keys()))

    # Add confidence scores
    transcription = add_confidence_per_emotion(
        transcription, tokenizer, model, explainer, label_mapping, id2label
    )

    # Save updated dataframe to a CSV
    updated_output_path = "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/Sentiment analysis/data/updated_with_confidence_per_emotion.csv"
    transcription.to_csv(updated_output_path, index=False)
    print(f"Updated transcription saved to {updated_output_path}")


if __name__ == "__main__":
    main()
