import serial
import requests
import json
import time
from datetime import datetime

# Configuration
COM_PORT = 'COM12'
BAUD_RATE = 115200
INFLUXDB_URL = 'http://localhost:8086'
INFLUXDB_TOKEN = 'ssem_token_123456789'
INFLUXDB_ORG = 'SSEM_Org'
INFLUXDB_BUCKET = 'ssem_data'

def send_to_influxdb(sensor_data):
    """Send sensor data to InfluxDB"""
    url = f"{INFLUXDB_URL}/api/v2/write"
    params = {
        'org': INFLUXDB_ORG,
        'bucket': INFLUXDB_BUCKET,
        'precision': 's'
    }
    headers = {
        'Authorization': f'Token {INFLUXDB_TOKEN}',
        'Content-Type': 'text/plain'
    }
    
    # Create InfluxDB line protocol
    timestamp = int(datetime.now().timestamp())
    data = f"environment,sensor_id={sensor_data['sensor_id']} temperature={sensor_data['temperature']},humidity={sensor_data['humidity']} {timestamp}"
    
    try:
        response = requests.post(url, params=params, headers=headers, data=data)
        if response.status_code == 204:
            print(f"✓ Data sent to InfluxDB: {sensor_data}")
        else:
            print(f"✗ Error sending data: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"✗ Connection error: {e}")

def is_expected_data(line):
    """Check if line is our expected JSON sensor data"""
    try:
        data = json.loads(line)
        # Check if it has the expected structure
        if ('sensor_id' in data and 
            'temperature' in data and 
            'humidity' in data):
            return True, data
        return False, None
    except json.JSONDecodeError:
        return False, None

def main():
    print(f"Starting ESP32 Data Reader on {COM_PORT}...")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    try:
        # Initialize serial connection
        ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=1)
        print(f"Connected to {COM_PORT} at {BAUD_RATE} baud\n")
        
        while True:
            if ser.in_waiting > 0:
                # Read line from serial
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                
                if line:
                    # Check if it's our expected sensor data
                    is_expected, sensor_data = is_expected_data(line)
                    
                    if is_expected:
                        # It's sensor data - send to InfluxDB
                        print(f"📨 {sensor_data}")
                        send_to_influxdb(sensor_data)
                    else:
                        # It's something else (boot messages, logs, etc.) - just print it
                        print(f"📝 {line}")
            
            # Small delay
            time.sleep(0.01)
            
    except serial.SerialException as e:
        print(f"✗ Serial port error: {e}")
    except KeyboardInterrupt:
        print("\n👋 Stopping ESP32 Data Reader...")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("Serial port closed")

if __name__ == "__main__":
    main()