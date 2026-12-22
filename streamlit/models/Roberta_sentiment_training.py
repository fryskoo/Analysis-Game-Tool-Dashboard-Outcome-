import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.utils import class_weight
from tensorflow.keras.optimizers.legacy import Adam
from transformers import RobertaTokenizer, TFRobertaForSequenceClassification


def main():
    # Load the dataset
    df = pd.read_csv(
        "C:/Users/neilr/Documents/BUAS year 3/Block A/Test/streamlit/data/goemotions_cleaned.csv"
    )
    df.dropna(subset=["sentences", "labels"], inplace=True)

    # Limit samples for balance
    data = (
        df.groupby("labels")
        .apply(lambda x: x.sample(n=min(len(x), 10000), random_state=42))
        .reset_index(drop=True)
    )

    # Split data into training and testing
    X = data["sentences"].tolist()
    y = data["labels"].tolist()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Tokenizer and model setup
    tokenizer = RobertaTokenizer.from_pretrained("roberta-base")
    train_encodings = tokenizer(
        X_train,
        truncation=True,
        padding=True,
        max_length=128,
        return_tensors="tf",
    )
    test_encodings = tokenizer(
        X_test,
        truncation=True,
        padding=True,
        max_length=128,
        return_tensors="tf",
    )

    train_labels = tf.convert_to_tensor(y_train)
    test_labels = tf.convert_to_tensor(y_test)

    # Calculate class weights
    class_weights = class_weight.compute_class_weight(
        "balanced", classes=np.unique(y_train), y=y_train
    )
    class_weights_dict = {i: weight for i, weight in enumerate(class_weights)}

    # Model definition
    model = TFRobertaForSequenceClassification.from_pretrained(
        "roberta-base", num_labels=6
    )

    optimizer = Adam(learning_rate=1e-5, epsilon=1e-8)
    loss_fn = tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True)
    metric = tf.keras.metrics.SparseCategoricalAccuracy("accuracy")

    model.compile(optimizer=optimizer, loss=loss_fn, metrics=[metric])

    # Training
    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor="val_accuracy", patience=3, restore_best_weights=True
    )

    history = model.fit(
        {
            "input_ids": train_encodings["input_ids"],
            "attention_mask": train_encodings["attention_mask"],
        },
        train_labels,
        validation_data=(
            {
                "input_ids": test_encodings["input_ids"],
                "attention_mask": test_encodings["attention_mask"],
            },
            test_labels,
        ),
        class_weight=class_weights_dict,
        epochs=10,
        batch_size=32,
        callbacks=[early_stopping],
    )

    # Save the model
    model.save_pretrained("../models/sentiment_model")
    tokenizer.save_pretrained("../models/sentiment_model")

    # Evaluate model
    results = model.evaluate(
        {
            "input_ids": test_encodings["input_ids"],
            "attention_mask": test_encodings["attention_mask"],
        },
        test_labels,
    )
    print(f"Test loss: {results[0]}, Test accuracy: {results[1]}")


if __name__ == "__main__":
    main()
