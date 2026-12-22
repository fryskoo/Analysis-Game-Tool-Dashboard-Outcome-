#!/usr/bin/env python3
"""
Empatica Data Preprocessing Pipeline

This module processes Empatica physiological sensor data files in batch.
It handles multiple participants' data folders, processes individual sensor files,
merges them, and calculates derived metrics.

Authors: Josephine van Gent, Romina Bleecke, Neil Ross Daniel Manohar
Date: 2025
"""

import pandas as pd
import numpy as np
import csv
import os
from datetime import datetime
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor
import warnings

warnings.filterwarnings('ignore')

class EmpaticaProcessor:
    """
    Processes Empatica data files in a given folder.
    
    This class reads all CSV files in the folder, adds timestamps, converts to DataFrames,
    cleans the data, handles missing values, standardizes the data, and saves processed files.
    """
    
    def __init__(self, folder_path, initial_timestamp):
        self.folder_path = folder_path
        self.initial_timestamp = initial_timestamp
        self.data = {}
        self.processed_data = {}
        
    def read_csv_files(self):
        """Read all CSV files in the folder and store them in a dictionary."""
        print(f"Reading CSV files from: {self.folder_path}")
        
        if not os.path.exists(self.folder_path):
            raise FileNotFoundError(f"Folder not found: {self.folder_path}")
        
        for filename in os.listdir(self.folder_path):
            if filename.endswith('.csv'):
                file_path = os.path.join(self.folder_path, filename)
                try:
                    with open(file_path, 'r') as file:
                        reader = csv.reader(file)
                        self.data[filename] = list(reader)
                    print(f"Read {filename}")
                except Exception as e:
                    print(f"Error reading {filename}: {e}")
    
    def add_timestamps(self):
        """Add a time_stamp column with incrementing values to each CSV file."""
        print("Adding timestamps...")
        
        for filename, rows in self.data.items():
            updated_rows = []
            for i, row in enumerate(rows):
                if row:  # Skip empty rows
                    time_stamp = self.initial_timestamp + i
                    updated_rows.append([time_stamp] + row)
            self.processed_data[filename] = updated_rows
    
    def convert_to_dataframe(self):
        """Convert each dataset with timestamps into a Pandas DataFrame."""
        print("Converting to DataFrames...")
        
        for filename, data in self.processed_data.items():
            if data:
                col_count = len(data[0])
                columns = ['time_stamp'] + [f'col_{i}' for i in range(1, col_count)]
                df = pd.DataFrame(data, columns=columns)
                
                # Convert all columns except 'time_stamp' to numeric
                for col in df.columns[1:]:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                
                self.processed_data[filename] = df
                print(f"Converted {filename} to DataFrame")
    
    def clean_and_transform_data(self):
        """Clean data by removing unnecessary rows and converting timestamps to datetime."""
        print("Cleaning and transforming data...")
        
        for filename, df in self.processed_data.items():
            if df.empty:
                print(f"Warning: Empty DataFrame for {filename}")
                continue
            
            df = df.iloc[2:].reset_index(drop=True)
            
            try:
                df['time_stamp'] = pd.to_datetime(df['time_stamp'], unit='s')
                self.processed_data[filename] = df
                print(f"Cleaned {filename}")
            except Exception as e:
                print(f"Error converting timestamps in {filename}: {e}")

    def handle_missing_values(self):
        """Handle missing values in the data using mean imputation."""
        print("Handling missing values...")
        
        imputer = SimpleImputer(strategy='mean')
        for filename, df in self.processed_data.items():
            numeric_columns = df.select_dtypes(include=np.number).columns
            
            if len(numeric_columns) > 0:
                df[numeric_columns] = imputer.fit_transform(df[numeric_columns])
                self.processed_data[filename] = df
                print(f"Imputed missing values in {filename}")
            else:
                print(f"No numeric columns to impute in {filename}")    

    def standardize_data(self):
        """Apply standardization to each numeric column in the data if present."""
        print("Standardizing data...")
        
        scaler = StandardScaler()
        for filename, df in self.processed_data.items():
            numeric_columns = df.select_dtypes(include=np.number).columns
            
            if len(numeric_columns) > 0:
                df[numeric_columns] = scaler.fit_transform(df[numeric_columns])
                self.processed_data[filename] = df
                print(f"Standardized {filename}")
            else:
                print(f"No numeric columns to standardize in {filename}")

    def save_processed_data(self):
        """Save each processed DataFrame back to CSV."""
        print("Saving processed data...")
        
        for filename, df in self.processed_data.items():
            output_file = os.path.join(self.folder_path, f'processed_{filename}')
            try:
                df.to_csv(output_file, index=False)
                print(f"Saved: {output_file}")
            except Exception as e:
                print(f"Error saving {output_file}: {e}")

    def process_all(self):
        """Complete end-to-end processing for all CSV files."""
        print(f"\nStarting processing for: {os.path.basename(self.folder_path)}")
        
        try:
            self.read_csv_files()
            self.add_timestamps()
            self.convert_to_dataframe()
            self.clean_and_transform_data()
            self.handle_missing_values()
            self.standardize_data()
            self.save_processed_data()
            print("Processing completed successfully\n")
            
        except Exception as e:
            print(f"Processing failed: {e}")
            raise


def process_folders_in_batch(base_path, folder_ids, initial_timestamp):
    """
    Process Empatica data files across multiple folders.
    
    Parameters:
    - base_path (str): The path to the main directory containing the PC folders
    - folder_ids (list of int): List of folder IDs to process
    - initial_timestamp (int): Initial timestamp to start incrementing from for all files
    """
    print(f"Starting batch processing for {len(folder_ids)} folders")
    
    for folder_id in folder_ids:
        folder_name = f"{folder_id:03}_PC" 
        folder_path = os.path.join(base_path, folder_name)
        
        # Check if folder exists
        if not os.path.isdir(folder_path):
            print(f"Folder {folder_path} does not exist. Skipping...")
            continue
        
        print(f"Processing folder: {folder_name}")
        
        try:
            processor = EmpaticaProcessor(folder_path, initial_timestamp)
            processor.process_all()
        except Exception as e:
            print(f"Failed to process {folder_name}: {e}")
        
        print(f"Finished processing folder: {folder_name}\n")


def process_and_save_dataframes(file_paths, column_mappings, output_folder, merged_output):
    """
    Reads CSV files, renames columns, converts time_stamp to datetime,
    saves the individual DataFrames as CSV files, merges them, and saves the merged DataFrame.
    
    Parameters:
        file_paths (list of str): List of CSV file paths
        column_mappings (list of dict): List of dictionaries for column renaming
        output_folder (str): Folder where processed files will be saved
        merged_output (str): File path to save the merged DataFrame
    
    Returns:
        pd.DataFrame: Merged DataFrame
    """
    merged_df = None

    for file_path, mapping in zip(file_paths, column_mappings):
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}, skipping...")
            continue
            
        # Read the CSV file
        df = pd.read_csv(file_path)

        # Rename columns
        df.rename(columns=mapping, inplace=True)

        df['time_stamp'] = pd.to_datetime(df['time_stamp'])

        output_file = os.path.join(output_folder, os.path.basename(file_path))
        df.to_csv(output_file, index=False)
        print(f"Processed DataFrame saved as: {output_file}")

        # Merge with the existing merged dataframe
        if merged_df is None:
            merged_df = df
        else:
            merged_df = merged_df.merge(df, on='time_stamp', how='outer')

    # Save the merged DataFrame to a CSV file
    if merged_df is not None:
        merged_df.to_csv(merged_output, index=False)
        print(f"Merged DataFrame saved as: {merged_output}")

    return merged_df


def merge_all_folders(base_path, folder_ids):
    column_mappings = [
        {'col_1': 'x', 'col_2': 'y', 'col_3': 'z'}, 
        {'col_1': 'bvp'},                            
        {'col_1': 'eda'},                            
        {'col_1': 'hr'},                             
        {'col_1': 't', 'col_2': 'ibi_t'},           
        {'col_1': 'temp'}                            
    ]

    print("Starting merge operations for all folders...")
    
    for folder_id in folder_ids:
        folder_name = f"{folder_id:03}_PC"
        folder_path = os.path.join(base_path, folder_name)
        
        if os.path.isdir(folder_path) and folder_name.endswith("_PC"):
            print(f"Processing folder: {folder_name}")
            
            file_paths = [
                os.path.join(folder_path, "processed_ACC.csv"),
                os.path.join(folder_path, "processed_BVP.csv"),
                os.path.join(folder_path, "processed_EDA.csv"),
                os.path.join(folder_path, "processed_HR.csv"),
                os.path.join(folder_path, "processed_IBI.csv"),
                os.path.join(folder_path, "processed_TEMP.csv")
            ]

            merged_output = os.path.join(folder_path, "merged_data.csv")
            
            # Process and merge the files
            merged_df = process_and_save_dataframes(
                file_paths, column_mappings, 
                output_folder=folder_path, 
                merged_output=merged_output
            )

            print(f"Finished processing folder: {folder_name}\n")


def calculate_hr_metrics(base_path, folder_ids):
    print("Calculating heart rate metrics...")
    
    for folder_id in folder_ids:
        folder_name = f"{folder_id:03}_PC"
        folder_path = os.path.join(base_path, folder_name)
        
        if os.path.isdir(folder_path) and folder_name.endswith("_PC"):
            merged_output = os.path.join(folder_path, "merged_data.csv")

            if not os.path.exists(merged_output):
                print(f"No merged data found for {folder_name}, skipping...")
                continue

            # Load the merged DataFrame
            merged_df = pd.read_csv(merged_output)

            if 'hr' not in merged_df.columns:
                print(f"No heart rate data in {folder_name}, skipping...")
                continue

            # Calculate baseline (mean of the first 10 seconds)
            baseline_hr = merged_df['hr'][:10].mean()

            # Calculate the difference from the baseline for each hr value
            merged_df['hr_difference_from_baseline'] = merged_df['hr'] - baseline_hr

            # Calculate the rolling standard deviation of these differences
            merged_df['hr_std'] = merged_df['hr_difference_from_baseline'].rolling(window=10, min_periods=1).std()

            # Save the updated merged DataFrame back to the file
            merged_df.to_csv(merged_output, index=False)
            print(f"Updated merged DataFrame for: {folder_name}")


def main():
    """Main function to run the complete pipeline."""
    
    # Configuration
    base_path = "./Logs - Empatica-20241017T135649Z-001/Logs - Empatica"
    folder_ids = list(range(0, 15))  
    initial_timestamp = 1633036800
    
    print("Empatica Data Processing Pipeline")
    print(f"Base path: {base_path}")
    print(f"Processing folders: {min(folder_ids)} to {max(folder_ids)}")
    
    process_folders_in_batch(base_path, folder_ids, initial_timestamp)
    
    merge_all_folders(base_path, folder_ids)
    
    calculate_hr_metrics(base_path, folder_ids)
    
    print("Complete pipeline finished")


def process_single_folder(folder_path, initial_timestamp=1633036800):
    processor = EmpaticaProcessor(folder_path, initial_timestamp)
    processor.process_all()


if __name__ == "__main__":
    main()