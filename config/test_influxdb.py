import requests
from datetime import datetime

# Test InfluxDB connection
INFLUXDB_URL = 'http://localhost:8086'
INFLUXDB_TOKEN = 'ssem_token_123456789'
INFLUXDB_ORG = 'SSEM_Org'
INFLUXDB_BUCKET = 'ssem_data'

def test_influxdb_connection():
    """Test if we can connect to InfluxDB"""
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
    
    # Create test data
    timestamp = int(datetime.now().timestamp())
    test_data = f"environment,sensor_id=test temperature=25.0,humidity=50.0 {timestamp}"
    
    try:
        response = requests.post(url, params=params, headers=headers, data=test_data)
        if response.status_code == 204:
            print("✓ SUCCESS: Test data sent to InfluxDB!")
            return True
        else:
            print(f"✗ ERROR: Failed to send data - {response.status_code}: {response.text}")
            return False
    except Exception as e:
        print(f"✗ CONNECTION ERROR: {e}")
        return False

if __name__ == "__main__":
    test_influxdb_connection()