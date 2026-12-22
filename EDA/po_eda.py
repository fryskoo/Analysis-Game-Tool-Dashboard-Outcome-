import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Show all columns
pd.set_option('display.max_columns', None)

def get_counts_with_full_levels(df, column_name, level_range):
    
    numeric_col = pd.to_numeric(df[column_name].iloc[1:], errors='coerce')
    counts = numeric_col.value_counts().sort_index()
    
    full_counts = pd.Series(0, index=level_range)
    full_counts.update(counts)
    return full_counts

def plot_stress_vs_happiness(df):
    """
    Plot the distribution of stress and happiness levels.
    """
    # Create full index from 1 to 10 to include missing values as 0
    all_levels = range(1, 11)

    # Get the counts for the existing levels
    stress_all = get_counts_with_full_levels(df, 'Stress', all_levels)
    happiness_all = get_counts_with_full_levels(df, 'Happiness', all_levels)

    # Reverse the stress counts so that level 1(high stress) becomes 10(less stress) to make sense in the plot
    stress_all_reversed = stress_all.iloc[::-1].reset_index(drop=True)

    # Set bar width and positions for side-by-side bars
    bar_width = 0.3
    x = np.arange(len(all_levels))

    # Plot bars side-by-side
    plt.bar(x - bar_width/2, stress_all_reversed.values, width=bar_width, color='#E74C3C', label='Stress')
    plt.bar(x + bar_width/2, happiness_all.values, width=bar_width, color='#2ECC71', label='Happiness')

    plt.xlabel("1 - Very Low, 10 - Very High")
    plt.ylabel("Count")
    plt.title("Distribution of Stress and Happiness")
    plt.xticks(ticks=x, labels=all_levels)
    plt.legend()
    plt.show()

def plot_ease_of_use_vs_confidence(df):
    """
    Plot the distribution of ease of use and confidence navigating levels.
    """
    # Create full index from 1 to 5 to include missing values as 0
    all_levels = range(1, 6)

    # Update the counts for the existing levels
    ease_of_use = get_counts_with_full_levels(df, "Ease of Use", all_levels)
    confidence = get_counts_with_full_levels(df, "Confidence Navigating", all_levels)

    # Set bar width and positions for side-by-side bars
    bar_width = 0.3
    x = np.arange(len(all_levels))

    # Plot bars side-by-side
    plt.bar(x - bar_width/2, ease_of_use.values, width=bar_width, color='#87ceeb', label='Ease of Use')
    plt.bar(x + bar_width/2, confidence.values, width=bar_width, color='#77e44e', label='Confidence Navigating')

    plt.xlabel("1 - Strongly Disagree, 5 - Strongly Agree")
    plt.ylabel("Count")
    plt.xticks(ticks=x, labels=all_levels)
    plt.legend()
    plt.show()

def plot_toolkit_invasiveness(df):
    """
    Plot the distribution of toolkit invasiveness levels.
    """
    # Create full index from 1 to 5 to include missing values as 0
    all_levels = range(1, 6)

    # Update the counts for the existing levels
    toolkit = get_counts_with_full_levels(df, "Toolkit Invasiveness", all_levels)

    # Set bar width and positions for side-by-side bars
    bar_width = 0.3
    x = np.arange(len(all_levels))

    # Plot bars side-by-side
    plt.bar(x, toolkit.values, width=bar_width, color='#ee7623', label='Toolkit Comfort')

    plt.xlabel("1 - Strongly Disagree, 5 - Strongly Agree")
    plt.ylabel("Count")
    plt.xticks(ticks=x, labels=all_levels)
    plt.legend()
    plt.show()

def process_pre_questionnaire():
    """
    Process the pre-questionnaire data.
    """
    print("# Pre Questionnaire")
    
    # Load the pre questionnaire data
    pre = pd.read_csv('PO/PO Pre Questionnaire.csv')

    # Drop the row with import ids and the test candidate row
    pre = pre.drop([1, 2]).reset_index(drop=True)

    # Drop useless columns
    pre = pre.drop(columns=[
        'IPAddress', 'RecipientLastName', 
        'RecipientFirstName', 'RecipientEmail', 
        'DistributionChannel', 'RecordedDate', 
        'ExternalReference', 'LocationLatitude', 
        'LocationLongitude', 'Duration (in seconds)',
        'Finished', 'Status'])

    # Rename for better readability
    pre = pre.rename(columns={                                          
        'Education_5_TEXT': 'Education_other',
        'Medical conditions_1_TEXT': 'Medical_conditions_yes',
        'Mental health_1_TEXT': 'Mental_health_yes',
        'Drugs': 'Substance',
        'Drugs_1_TEXT': 'Alcohol',
        'Drugs_2_TEXT': 'Recreational_drugs',
        'Nicotine_1_TEXT': 'Nicotine_yes',
        'Limitations_1_TEXT': 'Limitations_yes',
        'Emotion_1': 'Stress',
        'Emotion_2': 'Happiness',
        })

    # List of prompt columns
    prompt_cols = [
        'Prompt 1', 'Prompt 2', 'Prompt 3.1',
        'Prompt 3.2', 'Prompt 3.3', 'Prompt 3.4',
        'Prompt 4.1', 'Prompt 5.1', 'Prompt 5.2',
        'Prompt 6']

    # Select the question in the 1st row and replace \r\n and \n with a space
    pre.loc[0, prompt_cols] = pre.loc[0, prompt_cols].apply(
        lambda x: x.split('"')[1].split('"')[0].replace('\r\n', ' ').replace('\n', ' ') if '"' in x and '"' in x else x
    )

    # Plot stress vs happiness for pre-questionnaire
    print("Plotting stress vs happiness distribution (Pre-questionnaire)...")
    plot_stress_vs_happiness(pre)
    
    return pre

def process_post_questionnaire():
    """
    Process the post-questionnaire data.
    """
    print("# Post Questionnaire")
    
    # Load the post questionnaire data
    post = pd.read_csv('PO/PO Post Questionnaire.csv')

    # Drop the row with import ids and the test candidate row
    post = post.drop([1, 2]).reset_index(drop=True)

    # Drop useless columns
    post = post.drop(columns=[
        'IPAddress', 'RecipientLastName', 
        'RecipientFirstName', 'RecipientEmail', 
        'DistributionChannel', 'RecordedDate', 
        'ExternalReference', 'LocationLatitude', 
        'LocationLongitude', 'Duration (in seconds)',
        'Finished', 'Status'])

    # Rename for better readability
    post = post.rename(columns={   
        'Toolkit Instructions_2_TEXT': 'Toolkit Instructions_yes',
        'Emotion_1': 'Stress',
        'Emotion_2': 'Happiness',
        'Ease of Use_1': 'Ease of Use',
        'Ease of Use_2': 'Confidence Navigating',
        'User-friendly_1': 'User-friendly',
        'Scenario Generation_1': 'Scenario Generation',
        'Satisfaction_1': 'Satisfaction',
        'Toolkit Invasiveness_1': 'Toolkit Invasiveness',
        'ToolkitInvasiveness': 'Toolkit Invasiveness GD',
        'Realism_1': 'Realism',
        })

    # Plot stress vs happiness for post-questionnaire
    print("Plotting stress vs happiness distribution (Post-questionnaire)...")
    plot_stress_vs_happiness(post)
    
    # Plot ease of use vs confidence navigating
    print("Plotting ease of use vs confidence navigating...")
    plot_ease_of_use_vs_confidence(post)
    
    # Plot toolkit invasiveness
    print("Plotting toolkit invasiveness...")
    plot_toolkit_invasiveness(post)
    
    return post

def main():
    """
    Main function to run the entire EDA process.
    """
    print("Starting PO EDA Analysis...")
    print("=" * 50)
    
    # Process pre-questionnaire
    pre = process_pre_questionnaire()
    
    print("\n" + "=" * 50)
    
    # Process post-questionnaire
    post = process_post_questionnaire()
    
    # Save the processed dataframes
    print("\nSaving processed dataframes...")
    post.to_csv("PO/post_questionaire_processed.csv", index=False)
    pre.to_csv("PO/pre_questionaire_processed.csv", index=False)
    print("Saved processed data to CSV files.")
    
    print("\nEDA Analysis Complete!")

if __name__ == "__main__":
    main()