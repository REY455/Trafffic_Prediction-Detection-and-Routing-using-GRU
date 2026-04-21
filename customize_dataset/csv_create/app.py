from flask import Flask, render_template, request, make_response
import csv
import datetime

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['csv_file']
        start_datetime = datetime.datetime.fromisoformat(request.form['datetime_input'])
        junction = request.form['junction_select']
        
        # Read the uploaded file in text mode
        text_stream = file.stream.read().decode('utf-8').splitlines()
        
        # Process CSV
        csv_data = []
        reader = csv.DictReader(text_stream)
        for row in reader:
            if 'no_of_vehicles' in row:
                csv_data.append(row['no_of_vehicles'])
            else:
                return "Invalid CSV structure. Expected 'no_of_vehicles' column.", 400
        
        # Generate New CSV
        csv_content = []
        csv_content.append(['DateTime', 'Junction', 'Vehicles', 'ID'])  # Header
        
        id_counter = 1
        for vehicles in csv_data:
            new_row = [
                (start_datetime.strftime('%Y-%m-%d %H:%M')),  # DateTime
                junction,  # Junction
                vehicles,  # Vehicles
                f"{start_datetime.strftime('%Y%m')}{str(id_counter).zfill(4)}"  # ID
            ]
            csv_content.append(new_row)
            start_datetime += datetime.timedelta(hours=1)  # Increment DateTime by 1 hour
            id_counter += 1
        
        # Convert the CSV content to a string
        csv_string = '\n'.join([','.join(map(str, row)) for row in csv_content])
        
        # Send Generated CSV as Response
        response = make_response(csv_string)
        response.headers["Content-Disposition"] = "attachment; filename=generated_csv.csv"
        response.headers["Content-Type"] = "text/csv"
        return response
    
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
