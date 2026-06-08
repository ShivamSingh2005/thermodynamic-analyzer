import csv
import random
import uuid
from datetime import datetime, timedelta

def generate_test_data(num_rows: int, filename: str = "test_data.csv"):
    """
    Generate a CSV file with random sensor readings.
    
    Args:
        num_rows: how many sensor readings to generate
        filename: output file name
    """
    
    # How many unique sensors to simulate
    num_sensors = max(10, num_rows // 100)
    sensor_ids = [f"SENSOR_{i:03d}" for i in range(1, num_sensors + 1)]
    
    start_time = datetime.now()
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Header row
        writer.writerow([
            'sensor_id',
            'T',
            'P', 
            'RH',
            'mass_flow_rate',
            'timestamp'
        ])
        
        # Data rows
        for i in range(num_rows):
            writer.writerow([
                random.choice(sensor_ids),
                round(random.uniform(15.0, 45.0), 2),     # Temperature 15-45°C
                round(random.uniform(95000, 105000)),       # Pressure Pa
                round(random.uniform(0.30, 0.95), 2),      # RH 30-95%
                round(random.uniform(0.5, 5.0), 2),        # mass flow kg/s
                (start_time + timedelta(seconds=i)).strftime("%Y-%m-%dT%H:%M:%S")
            ])
    
    print(f"Generated {num_rows} rows → {filename}")
    print(f"Sensors: {num_sensors} unique sensors")
    print(f"File size: {round(__import__('os').path.getsize(filename) / 1024, 2)} KB")


# Change this number to generate any amount of data
NUM_ROWS = 100

generate_test_data(NUM_ROWS, "test_data.csv")