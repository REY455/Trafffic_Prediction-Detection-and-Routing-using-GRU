from flask import Flask, request, jsonify, send_file, render_template
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
RESULT_FOLDER = 'results'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/merge_csv', methods=['POST'])
def merge_csv():
    try:
        # Check if files are in the request
        if 'file1' not in request.files or 'file2' not in request.files:
            return jsonify({'error': 'Please upload both file1 and file2.'}), 400

        # Get the files
        file1 = request.files['file1']
        file2 = request.files['file2']

        # Save the files temporarily
        file1_path = os.path.join(UPLOAD_FOLDER, 'file1.csv')
        file2_path = os.path.join(UPLOAD_FOLDER, 'file2.csv')
        file1.save(file1_path)
        file2.save(file2_path)

        # Read the CSV files
        df1 = pd.read_csv(file1_path, header=0)
        df2 = pd.read_csv(file2_path, header=0)

        # Concatenate the two dataframes
        merged_df = pd.concat([df1, df2], ignore_index=True)

        # Remove duplicate headers, if any
        merged_df = merged_df[~merged_df['DateTime'].str.contains('DateTime', na=False)]

        # Sort by DateTime column
        merged_df['DateTime'] = pd.to_datetime(merged_df['DateTime'], errors='coerce')
        merged_df = merged_df.sort_values(by='DateTime').dropna(subset=['DateTime'])

        # Add the unified header
        merged_df.columns = ['DateTime', 'Junction', 'Vehicles', 'ID']

        # Save the final CSV
        result_file = os.path.join(RESULT_FOLDER, 'merged_sorted.csv')
        merged_df.to_csv(result_file, index=False)

        # Return the resulting file
        return send_file(result_file, as_attachment=True)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
