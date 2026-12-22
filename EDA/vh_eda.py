import pandas as pd
import os
import matplotlib.pyplot as plt
import seaborn as sns

# Show all columns
pd.set_option('display.max_columns', None)
pd.set_option("future.no_silent_downcasting", True)

def load_vh_data():
    """Load and process Virtual Humans webcam data"""
    # Define the folder path
    folder_path = 'VH'
    # Empty df to collect all data
    df = pd.DataFrame()
    # Read all files
    for name in os.listdir(folder_path):
        # Create dir path
        dir_path = os.path.join(folder_path, name)
        # Check for the participant's dir
        if os.path.isdir(dir_path):
            # Create file path
            path = os.path.join(dir_path, "processed", "csv", "webcam_data.csv")
            try:
                # Read and append the data
                opf = pd.read_csv(path)
                df = pd.concat([df, opf])
                time = opf['timestamp'].iloc[-1]
                print(f"{name}: Time: {int(time // 60)}:{int(time % 60)}")
            except FileNotFoundError:
                print(f"{name}: No data")
    return df

def plot_emotion_distribution(df):
    """Plot the distribution of detected emotions"""
    # Count the emotions
    emotion_counts = df['emotion'].value_counts()

    # Plot
    plt.figure(figsize=(8, 5))
    ax = emotion_counts.plot(kind='bar')
    plt.title('Detected Emotions Distribution')
    plt.xlabel('Emotion')
    ax.yaxis.set_visible(False)

    # Add count labels on top of each bar
    for i, count in enumerate(emotion_counts.values):
        ax.text(i, count + 0.5, str(count), ha='center', va='bottom')

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def load_qualtrics_data():
    """Load and process Qualtrics survey data"""
    # Read the data
    qst = pd.read_csv('VH\\qualtrics_data.csv')

    # Drop the row with import ids
    qst = qst.drop([1]).reset_index(drop=True)

    # Identify columns where all values are NaN except in the first row
    cols_to_drop = qst.columns[(qst.iloc[1:].isna()).all()]

    # And drop them
    qst = qst.drop(columns=cols_to_drop)

    # Drop useless columns
    qst = qst.drop(columns=[
        'IPAddress', 'DistributionChannel',
        'RecordedDate', 'LocationLatitude', 
        'LocationLongitude', 'Duration (in seconds)',
        'Finished', 'Status', 'QID129',
        'UserLanguage', 'Fullscreen',
        'participantID'])

    # Rename for better readability
    qst = qst.rename(columns={                                          
        'QID127': 'Consent_Form',
        'QID130': 'Medical_condition',
        'QID131': 'Substance_influence',
        'QID132_1':'Stress_pre',
        'QID132_2':'Happiness_pre',
        'QID133': 'Emotional_state',
        'QID138_1': 'Toolkit_comfort',
        'QID139': 'Toolkit_comments',
        'QID140': 'Moments',
        'QID141_1': 'Stress_post',
        'QID141_2': 'Happiness_post'
        })

    # Emotion Recognition columns
    emo_regoc_cols = qst.columns[qst.isna().any()].tolist()[1:-2]
    # Replace NaNs with 0
    qst[emo_regoc_cols] = qst[emo_regoc_cols].fillna(0)
    
    return qst

def load_timestamps_data():
    """Load and process timestamps data"""
    # Read timestamps for 3 participants
    tms = pd.read_csv('VH\\timestamps.csv')

    # Get all the columns with the name of the participants
    name_columns = tms.columns[1:]

    def to_seconds(x):
        return int(x.split(':')[0]) * 60 + int(x.split(':')[1]) if ':' in str(x) else float(x)

    # Convert the timestamps to seconds
    tms[name_columns] = tms[name_columns].map(to_seconds)

    # Split using regex
    tms[['Gender', 'Emotion', 'Type']] = tms['VH'].str.extract(r'(F1|M1)_(\\w+)_(DYN|STA)')

    # Replace gender codes
    tms['Gender'] = tms['Gender'].replace({'F1': 'Female', 'M1': 'Male'})

    # Replace type codes
    tms['Type'] = tms['Type'].replace({'STA': 'Image', 'DYN': 'Video'})

    # Replace emotion codes
    tms['Emotion'] = tms['Emotion'].replace({
        'Ang': 'Anger',
        'Dis': 'Disgust',
        'Happ': 'Happiness',
        'Sad': 'Sadness',
        'Neu': 'Neutral',
        'Sur': 'Surprise',
        })

    # Reorder Columns
    tms = tms[['VH', 'Gender', 'Emotion', 'Type'] + list(name_columns)]
    
    return tms, name_columns

def mimicry(df, column=None, delay=2):
    """Analyze emotion mimicry between virtual humans and participants"""
    # Get name columns from the dataframe
    name_columns = [col for col in df.columns if col in ['Benjamin', 'Joonas', 'Yuliia']]
    
    # See the ideal case for mimicry
    duration = 0.093  # The duration of one instance of OpenFace data
    ideal_count = round((6 - delay) / duration, 0) * len(name_columns) * 2

    # Loop over the participants
    for name in name_columns:
        # Read the emotion predictions for the participant
        opf = pd.read_csv(os.path.join('VH', name, 'processed', 'csv', 'webcam_data.csv'))

        # Empty list to store all the predicted emotions
        preds = []

        # Loop over all rows in tms
        for _, row in df.iterrows():
            start_time = row[name] + delay
            end_time = row[name] + 6

            filtered = opf[(opf['timestamp'] >= start_time) & (opf['timestamp'] <= end_time)]

            if not filtered.empty:
                target_emotion = row['Emotion']
                emotion_count = (filtered['emotion'] == target_emotion).sum()
            else:
                emotion_count = 0
            preds.append(emotion_count)

        # Add the participant's emotion predictions to the DataFrame
        df[f'{name}_emo'] = preds

    results = {}

    # Emotion color map
    emotion_colors = {
        'Anger': (1.0, 0.0, 0.0),
        'Disgust': (0.50, 0.0, 0.50),
        'Fear': (1.0, 0.75, 0.79),
        'Happiness': (0.94, 0.92, 0.28),
        'Sadness': (0.24, 0.49, 0.87),
        'Surprise': (1.0, 0.64, 0.0),
        'Neutral': (0.62, 0.62, 0.62)
    }

    # Collect emotion counts
    if column is not None:
        # Get the categories
        for itm in df[column].unique():
            # Slice based on the category
            itm_df = df[df[column] == itm]
            emotion_counts = {}
            # Iterate over all emotions
            for emotion in itm_df['Emotion'].unique():
                emo_count = itm_df.filter(regex='_emo$')[itm_df['Emotion'] == emotion].sum().sum()
                emotion_counts[emotion] = emo_count
            # Save the emotion count
            results[itm] = emotion_counts
        # Split in half because we are splitting the data
        ideal_count /= 2 
    else:
        emotion_counts = {}
        # Iterate over all emotions
        for emotion in df['Emotion'].unique():
            emo_count = df.filter(regex='_emo$')[df['Emotion'] == emotion].sum().sum()
            emotion_counts[emotion] = emo_count
        # Save the emotion count
        results['Emotions'] = emotion_counts

    # Fill in missing data with 0 (if any)
    results_df = pd.DataFrame(results).fillna(0)

    # Color mapping for each emotion
    bar_colors = [emotion_colors.get(emotion, (0.5, 0.5, 0.5)) for emotion in results_df.index]

    # Plot
    ax = results_df.T.plot(kind='bar', figsize=(6, 3), color=bar_colors)
    # Add ideal count line
    ax.axhline(y=ideal_count, color='black', linestyle='--', label='Ideal Case')
    plt.title('Emotion Mimicry')
    plt.legend(title='Emotion')
    ax.get_yaxis().set_visible(False)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    plt.tight_layout()
    plt.show()

def main():
    """Main function to run the analysis"""
    print("Loading Virtual Humans webcam data...")
    df = load_vh_data()
    
    print("\nPlotting emotion distribution...")
    plot_emotion_distribution(df)
    
    print("Loading Qualtrics data...")
    qst = load_qualtrics_data()
    
    print("Loading timestamps data...")
    tms, name_columns = load_timestamps_data()
    
    print("\nAnalyzing overall emotion mimicry...")
    mimicry(tms)
    
    print("\nAnalyzing emotion mimicry by type (Image vs Video)...")
    mimicry(tms, column='Type')
    
    print("\nAnalyzing emotion mimicry by gender...")
    mimicry(tms, column='Gender')

if __name__ == "__main__":
    main()