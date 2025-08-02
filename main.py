from flask import Flask, jsonify, request
from flask_cors import CORS
import serial
import time
import threading

app = Flask(__name__)
# Enable CORS for all origins
CORS(app, origins="*")
arduino = None
lock = threading.Lock()
autoLightMode = False  # Initialize the mode variable

def initialize_arduino():
    """Initialize Arduino connection to COM16 only"""
    global arduino
    
    try:
        print("Attempting to connect to COM16...")
        arduino = serial.Serial(port='COM16', baudrate=115200, timeout=1)
        print("Successfully connected to Arduino on COM16")
        time.sleep(2)  # Give Arduino time to reset
        return True
    except serial.SerialException as e:
        print(f"Failed to connect to COM16: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False

def send_command(cmd):
    """Send command to Arduino with error handling"""
    if arduino is None:
        return "Arduino not connected to COM16"
    
    try:
        with lock:
            # Clear any pending data
            arduino.flushInput()
            arduino.flushOutput()
            
            arduino.write(bytes(cmd + '\n', 'utf-8'))
            time.sleep(0.3)  # wait for response
            response = arduino.readline().decode('utf-8').strip()
        return response if response else "No response from Arduino"
    except Exception as e:
        return f"Communication error: {str(e)}"

@app.route('/')
def index():
    """Serve the LED control interface"""
    return r''' 
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Arduino LED Control</title>
     <style> * { margin: 0; padding: 0; box-sizing: border-box; }

    body {

        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;

        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

        min-height: 100vh;

        display: flex;

        justify-content: center;

        align-items: center;

        padding: 20px;

    }

    

    .container {

        background: rgba(255, 255, 255, 0.95);

        border-radius: 20px;

        padding: 40px;

        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);

        text-align: center;

        max-width: 600px;

        width: 100%;

    }

    

    h1 {

        color: #333;

        margin-bottom: 10px;

        font-size: 2.5em;

        font-weight: 300;

    }

    

    .subtitle {

        color: #666;

        margin-bottom: 40px;

        font-size: 1.1em;

    }

    

    .status {

        background: #f8f9fa;

        border-radius: 10px;

        padding: 15px;

        margin-bottom: 30px;

        border-left: 4px solid #28a745;

    }

    

    .status.disconnected {

        border-left-color: #dc3545;

    }

    

    .status-text {

        font-weight: 500;

        color: #333;

    }

    

    .button-grid {

        display: grid;

        grid-template-columns: repeat(2, 1fr);

        gap: 20px;

        margin-bottom: 30px;

    }

    

    .led-button {

        background: linear-gradient(145deg, #f0f0f0, #cacaca);

        border: none;

        border-radius: 15px;

        padding: 25px 20px;

        font-size: 1.2em;

        font-weight: 600;

        color: #333;

        cursor: pointer;

        transition: all 0.3s ease;

        box-shadow: 0 8px 15px rgba(0, 0, 0, 0.1);

    }

    

    .led-button:hover {

        transform: translateY(-3px);

        box-shadow: 0 12px 25px rgba(0, 0, 0, 0.15);

    }

    

    .led-button:active {

        transform: translateY(-1px);

        box-shadow: 0 5px 10px rgba(0, 0, 0, 0.2);

    }

    

    .led-button.on {

        background: linear-gradient(145deg, #ff6b6b, #ee5a52);

        color: white;

        box-shadow: 0 8px 15px rgba(255, 107, 107, 0.4);

    }

    

    .led-button.loading {

        opacity: 0.7;

        pointer-events: none;

    }

    

    .control-buttons {

        display: grid;

        grid-template-columns: repeat(3, 1fr);

        gap: 15px;

        margin-bottom: 30px;

    }

    

    .control-button {

        border: none;

        border-radius: 8px;

        padding: 12px;

        font-size: 0.9em;

        font-weight: 500;

        cursor: pointer;

        transition: all 0.3s ease;

    }

    

    .control-button.all-on {

        background: linear-gradient(145deg, #28a745, #20c997);

        color: white;

    }

    

    .control-button.all-off {

        background: linear-gradient(145deg, #dc3545, #c82333);

        color: white;

    }

    

    .control-button.refresh {

        background: linear-gradient(145deg, #17a2b8, #138496);

        color: white;

    }

    

    .control-button:hover {

        transform: translateY(-2px);

        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);

    }

    

    .sensor-display {

        display: grid;

        grid-template-columns: repeat(2, 1fr);

        gap: 15px;

        margin-bottom: 20px;

    }

    

    .sensor-card {

        background: linear-gradient(145deg, #f8f9fa, #e9ecef);

        border-radius: 15px;

        padding: 20px;

        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);

        transition: all 0.3s ease;

    }

    

    .sensor-card:hover {

        transform: translateY(-2px);

        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);

    }

    

    .sensor-title {

        font-size: 1.1em;

        font-weight: 600;

        color: #333;

        margin-bottom: 10px;

        display: flex;

        align-items: center;

        justify-content: center;

    }

    

    .sensor-value {

        font-size: 2em;

        font-weight: bold;

        color: #007bff;

        margin-bottom: 5px;

    }

    

    .sensor-unit {

        font-size: 0.9em;

        color: #666;

    }

    

    .sensor-status {

        width: 10px;

        height: 10px;

        border-radius: 50%;

        background: #28a745;

        display: inline-block;

        margin-right: 8px;

        animation: pulse 2s infinite;

    }

    

    .sensor-status.error {

        background: #dc3545;

        animation: none;

    }

    

    @keyframes pulse {

        0% { opacity: 1; }

        50% { opacity: 0.5; }

        100% { opacity: 1; }

    }

    

    .response {

        margin-top: 20px;

        padding: 15px;

        background: #f8f9fa;

        border-radius: 8px;

        border-left: 4px solid #007bff;

        text-align: left;

        font-family: monospace;

        max-height: 200px;

        overflow-y: auto;

    }

    

    .led-icon {

        display: inline-block;

        width: 12px;

        height: 12px;

        background: #ccc;

        border-radius: 50%;

        margin-right: 8px;

        transition: all 0.3s ease;

    }

    

    .led-button.on .led-icon {

        background: #ffff00;

        box-shadow: 0 0 10px rgba(255, 255, 0, 0.6);

    }

    

    .log-entry {

        margin-bottom: 5px;

        padding: 5px;

        border-bottom: 1px solid #eee;

    }

    

    .log-entry:last-child {

        border-bottom: none;

    }

    

    .update-indicator {

        font-size: 0.8em;

        color: #666;

        margin-top: 5px;

    }

</style>
</head>
<body>
    <div class="container">
        <h1>🔌 Arduino Control</h1>
        <p class="subtitle">LED & Sensor Control Interface</p>
        
        <div class="status" id="status">
            <div class="status-text">🔄 Checking connection...</div>
        </div>
        
        <div class="button-grid">
            <button class="led-button" onclick="toggleLED(1)" id="led1">
                <span class="led-icon"></span>LED 1
            </button>
            <button class="led-button" onclick="toggleLED(2)" id="led2">
                <span class="led-icon"></span>LED 2
            </button>
            <button class="led-button" onclick="toggleLED(3)" id="led3">
                <span class="led-icon"></span>LED 3
            </button>
            <button class="led-button" onclick="toggleLED(4)" id="led4">
                <span class="led-icon"></span>LED 4
            </button>
        </div>
        
        <div class="control-buttons">
            <button class="control-button all-on" onclick="allLEDs('on')">🔆 ALL ON</button>
            <button class="control-button all-off" onclick="allLEDs('off')">🔅 ALL OFF</button>
            <button class="control-button refresh" onclick="refreshStatus()">🔄 REFRESH</button>
            <button class="control-button toggle-mode" onclick="toggleMode()">🔄 TOGGLE MODE</button> <!-- New button -->
        </div>
        
        <div class="sensor-display">
            <div class="sensor-card">
                <div class="sensor-title">
                    <span class="sensor-status" id="gas-status"></span>
                    📊 Gas Sensor
                </div>
                <div class="sensor-value" id="gas-value">---</div>
                <div class="sensor-unit">ppm</div>
                <div class="update-indicator" id="gas-update">Waiting for data...</div>
            </div>
            <div class="sensor-card">
                <div class="sensor-title">
                    <span class="sensor-status" id="ldr-status"></span>
                    💡 Light Sensor
                </div>
                <div class="sensor-value" id="ldr-value">---</div>
                <div class="sensor-unit">lux</div>
                <div class="update-indicator" id="ldr-update">Waiting for data...</div>
            </div>
        </div>
        
        <div class="response" id="response" style="display: block;">
            <div class="log-entry">Ready... Click buttons to see responses</div>
        </div>
    </div>

    <script>
        let sensorPollingInterval;
        
        // Check connection status on page load
        checkStatus();
        startSensorPolling();
        
        async function checkStatus() {
            try {
                const response = await fetch('/status');
                const data = await response.json();
                const statusEl = document.getElementById('status');
                
                if (data.arduino_connected) {
                    statusEl.className = 'status';
                    statusEl.innerHTML = '<div class="status-text">✅ Arduino connected on ' + data.port + '</div>';
                } else {
                    statusEl.className = 'status disconnected';
                    statusEl.innerHTML = '<div class="status-text">❌ Arduino not connected</div>';
                }
            } catch (error) {
                const statusEl = document.getElementById('status');
                statusEl.className = 'status disconnected';
                statusEl.innerHTML = '<div class="status-text">❌ Server connection error</div>';
            }
        }
        
        function startSensorPolling() {
            // Poll sensors every 1 second
            sensorPollingInterval = setInterval(async () => {
                await pollSensors();
            }, 1000);
            
            // Initial poll
            pollSensors();
        }
        
        async function pollSensors() {
            // Poll gas sensor
            try {
                const gasResponse = await fetch('/sensor/gas');
                const gasData = await gasResponse.json();
                updateSensorDisplay('gas', gasData.result);
            } catch (error) {
                updateSensorDisplay('gas', 'Error: ' + error.message, true);
            }
            
            // Poll light sensor
            try {
                const ldrResponse = await fetch('/sensor/ldr');
                const ldrData = await ldrResponse.json();
                updateSensorDisplay('ldr', ldrData.result);
            } catch (error) {
                updateSensorDisplay('ldr', 'Error: ' + error.message, true);
            }
        }
        
        function updateSensorDisplay(sensorType, value, isError = false) {
            const valueEl = document.getElementById(sensorType + '-value');
            const statusEl = document.getElementById(sensorType + '-status');
            const updateEl = document.getElementById(sensorType + '-update');
            
            if (isError) {
                valueEl.textContent = 'Error';
                statusEl.className = 'sensor-status error';
                updateEl.textContent = 'Connection error';
            } else {
                // Extract numeric value from response if possible
                const numericValue = extractNumericValue(value);
                valueEl.textContent = numericValue !== null ? numericValue : value;
                statusEl.className = 'sensor-status';
                updateEl.textContent = 'Last update: ' + new Date().toLocaleTimeString();
            }
        }
        
        function extractNumericValue(response) {
            // Try to extract numeric value from Arduino response
            const match = response.match(/(\d+\.?\d*)/);
            return match ? parseFloat(match[1]) : null;
        }
        
        async function toggleLED(ledNumber) {
            const button = document.getElementById('led' + ledNumber);
            button.classList.add('loading');
            
            try {
                const response = await fetch('/sensor/toggle_led' + ledNumber);
                const data = await response.json();
                
                // FIXED: Proper state detection based on Arduino response
                const responseText = data.result.toLowerCase();
                if (responseText.includes('led' + ledNumber + ' on') || responseText.includes('on')) {
                    button.classList.add('on');
                } else if (responseText.includes('led' + ledNumber + ' off') || responseText.includes('off')) {
                    button.classList.remove('on');
                }
                
                addLogEntry('LED ' + ledNumber + ': ' + data.result);
            } catch (error) {
                addLogEntry('Error toggling LED ' + ledNumber + ': ' + error.message);
            } finally {
                button.classList.remove('loading');
            }
        }
        
        async function allLEDs(action) {
            try {
                const command = action === 'on' ? 'all_on' : 'all_off';
                const response = await fetch('/sensor/' + command);
                const data = await response.json();
                
                // Update all button states based on action
                for (let i = 1; i <= 4; i++) {
                    const button = document.getElementById('led' + i);
                    if (action === 'on') {
                        button.classList.add('on');
                    } else {
                        button.classList.remove('on');
                    }
                }
                
                addLogEntry('All LEDs ' + action.toUpperCase() + ': ' + data.result);
            } catch (error) {
                addLogEntry('Error controlling all LEDs: ' + error.message);
            }
        }
        
        async function refreshStatus() {
            try {
                const response = await fetch('/sensor/status');
                const data = await response.json();
                
                // Parse status response (LED1:ON,LED2:OFF,LED3:ON,LED4:OFF)
                if (data.result && data.result.includes('LED')) {
                    const statusParts = data.result.split(',');
                    statusParts.forEach(part => {
                        const [led, state] = part.split(':');
                        const ledNumber = led.replace('LED', '');
                        const button = document.getElementById('led' + ledNumber);
                        
                        if (button) {
                            if (state === 'ON') {
                                button.classList.add('on');
                            } else {
                                button.classList.remove('on');
                            }
                        }
                    });
                }
                
                addLogEntry('Status refreshed: ' + data.result);
            } catch (error) {
                addLogEntry('Error refreshing status: ' + error.message);
            }
        }
        
        async function toggleMode() {
            try {
                const response = await fetch('/sensor/toggle_mode', { method: 'POST' });
                const data = await response.json();
                addLogEntry('Mode toggled: ' + data.result);
            } catch (error) {
                addLogEntry('Error toggling mode: ' + error.message);
            }
        }
        
        function addLogEntry(message) {
            const responseEl = document.getElementById('response');
            const logEntry = document.createElement('div');
            logEntry.className = 'log-entry';
            logEntry.textContent = new Date().toLocaleTimeString() + ' - ' + message;
            
            // Add to top of log
            if (responseEl.firstChild) {
                responseEl.insertBefore(logEntry, responseEl.firstChild);
            } else {
                responseEl.appendChild(logEntry);
            }
            
            // Keep only last 10 entries
            const entries = responseEl.querySelectorAll('.log-entry');
            if (entries.length > 10) {
                entries[entries.length - 1].remove();
            }
            
            // Scroll to top
            responseEl.scrollTop = 0;
        }
        
        // Refresh status every 10 seconds
        setInterval(checkStatus, 10000);
        
        // Auto-refresh LED status every 30 seconds
        setInterval(refreshStatus, 30000);
        
        // Clean up interval when page is unloaded
        window.addEventListener('beforeunload', () => {
            if (sensorPollingInterval) {
                clearInterval(sensorPollingInterval);
            }
        });
    </script>
</body>
</html>
    '''

@app.route('/sensor/<sensor_name>', methods=['GET'])
def get_sensor(sensor_name):
    valid_commands = ['gas', 'ldr', 'toggle_led1', 'toggle_led2', 'toggle_led3', 'toggle_led4', 'status', 'all_on', 'all_off']
    if sensor_name not in valid_commands:
        return jsonify({'error': 'Invalid sensor/command'}), 400
    
    if arduino is None:
        return jsonify({'error': 'Arduino not connected to COM16'}), 500
    
    result = send_command(sensor_name)
    return jsonify({'result': result})

@app.route('/status', methods=['GET'])
def get_status():
    """Check connection status"""
    return jsonify({
        'arduino_connected': arduino is not None,
        'port': 'COM16' if arduino else None
    })

@app.route('/reconnect', methods=['POST'])
def reconnect():
    """Attempt to reconnect to COM16"""
    global arduino
    if arduino:
        try:
            arduino.close()
        except:
            pass
        arduino = None
    
    success = initialize_arduino()
    return jsonify({'success': success})

@app.route('/sensor/toggle_mode', methods=['POST'])
def toggle_mode():
    """Toggle between automatic and manual mode"""
    global autoLightMode  # Declare global variable before using it
    if arduino is None:
        return jsonify({'error': 'Arduino not connected to COM16'}), 500
    
    # Send the command to toggle mode
    result = send_command('auto_light_on' if autoLightMode else 'auto_light_off')
    autoLightMode = not autoLightMode  # Toggle the mode
    return jsonify({})

# Add debug endpoint to test Arduino responses
@app.route('/debug')
def debug():
    """Debug endpoint to test Arduino communication"""
    if arduino is None:
        return jsonify({'error': 'Arduino not connected'})
    
    test_results = []
    commands = ['status', 'toggle_led1', 'toggle_led1']  # Toggle twice to see both states
    
    for cmd in commands:
        result = send_command(cmd)
        test_results.append(f"{cmd}: {result}")
        time.sleep(0.5)
    
    return jsonify({'debug_results': test_results})

if __name__ == "__main__":
    if not initialize_arduino():
        print("\nError: Could not connect to COM16")
        print("The server will still start, but Arduino commands will fail")
        print("Use /reconnect endpoint to try connecting again")
    
    print(f"\nStarting Flask server...")
    print("Visit http://localhost:5000/debug to test Arduino communication")
    app.run(debug=True, use_reloader=False)  # use_reloader=False prevents double initialization
