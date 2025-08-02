// Arduino LED and Sensor Control with Physical Button
// Compatible with Serial Monitor and Flask web interface

// Pin definitions
const int LED1_PIN = A2;
const int LED2_PIN = A3;
const int LED3_PIN = A4;
const int LED4_PIN = A5;
const int GAS_SENSOR_PIN = A0;
const int LDR_SENSOR_PIN = 5;  // Digital pin 5 for LDR
const int BUZZER_PIN = 9;      // Buzzer pin
const int MODE_BUTTON_PIN = 2; // Push button to toggle modes (with internal pull-up)

// LED states
bool led1_state = false;
bool led2_state = false;
bool led3_state = false;
bool led4_state = false;

// System states
bool autoLightMode = false;     // Automatic light control mode
bool lastButtonState = HIGH;    // Button is active LOW (pulled up)
bool debounceFlag = false;      // Prevents button bounce
unsigned long lastDebounceTime = 0;
const unsigned long debounceDelay = 50;

void setup() {
  // Initialize serial communication
  Serial.begin(115200);
  
  // Initialize LED pins as outputs
  pinMode(LED1_PIN, OUTPUT);
  pinMode(LED2_PIN, OUTPUT);
  pinMode(LED3_PIN, OUTPUT);
  pinMode(LED4_PIN, OUTPUT);
  
  // Initialize sensor pins as inputs
  pinMode(GAS_SENSOR_PIN, INPUT);
  pinMode(LDR_SENSOR_PIN, INPUT);  // Digital input for LDR
  
  // Initialize buzzer pin as output
  pinMode(BUZZER_PIN, OUTPUT);
  
  // Initialize mode button with internal pull-up
  pinMode(MODE_BUTTON_PIN, INPUT_PULLUP);
  
  // Turn off all LEDs and buzzer initially
  allLEDsOff();
  digitalWrite(BUZZER_PIN, LOW);
  
  // Send ready message
  Serial.println("System Ready");
  Serial.print("Current Mode: ");
  Serial.println(autoLightMode ? "AUTO" : "MANUAL");
}

void loop() {
  // Check mode button
  checkModeButton();
  
  // Check gas sensor and activate buzzer if needed
  checkGasSensor();
  
  // Check LDR sensor if in auto mode
  if (autoLightMode) {
    checkLDRSensor();
  }
  
  // Check for incoming serial commands
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    processCommand(command);
  }
}

void checkModeButton() {
  int currentButtonState = digitalRead(MODE_BUTTON_PIN);
  
  // Check for button press (LOW because of pull-up)
  if (currentButtonState == LOW && lastButtonState == HIGH && !debounceFlag) {
    debounceFlag = true;
    lastDebounceTime = millis();
  }
  
  if (debounceFlag && (millis() - lastDebounceTime) > debounceDelay) {
    if (currentButtonState == LOW) { // Button still pressed after debounce
      autoLightMode = !autoLightMode; // Toggle mode
      Serial.print("Mode changed to: ");
      Serial.println(autoLightMode ? "AUTO" : "MANUAL");
      if (!autoLightMode) {
        // When switching to manual mode, restore LEDs to last manual state
        updateLEDs();
      }
    }
    debounceFlag = false;
  }
  
  lastButtonState = currentButtonState;
}

void checkGasSensor() {
  int gasValue = analogRead(GAS_SENSOR_PIN);
  digitalWrite(BUZZER_PIN, gasValue > 400 ? HIGH : LOW);
}

void checkLDRSensor() {
  int ldrValue = digitalRead(LDR_SENSOR_PIN);
  if (ldrValue == HIGH) { // Darkness detected
    allLEDsOn();
  } else {
    allLEDsOff();
  }
}

void allLEDsOn() {
  led1_state = led2_state = led3_state = led4_state = true;
  updateLEDs();
}

void allLEDsOff() {
  led1_state = led2_state = led3_state = led4_state = false;
  updateLEDs();
}

void updateLEDs() {
  digitalWrite(LED1_PIN, led1_state ? HIGH : LOW);
  digitalWrite(LED2_PIN, led2_state ? HIGH : LOW);
  digitalWrite(LED3_PIN, led3_state ? HIGH : LOW);
  digitalWrite(LED4_PIN, led4_state ? HIGH : LOW);
}

void processCommand(String cmd) {
  if (cmd == "toggle_led1") {
    if (!autoLightMode) {
      led1_state = !led1_state;
      digitalWrite(LED1_PIN, led1_state);
      Serial.println(led1_state ? "LED1 ON" : "LED1 OFF");
    } else {
      Serial.println("Cannot toggle - AUTO mode active");
    }
  } 
  else if (cmd == "toggle_led2") {
    if (!autoLightMode) {
      led2_state = !led2_state;
      digitalWrite(LED2_PIN, led2_state);
      Serial.println(led2_state ? "LED2 ON" : "LED2 OFF");
    } else {
      Serial.println("Cannot toggle - AUTO mode active");
    }
  }
  else if (cmd == "toggle_led3") {
    if (!autoLightMode) {
      led3_state = !led3_state;
      digitalWrite(LED3_PIN, led3_state);
      Serial.println(led3_state ? "LED3 ON" : "LED3 OFF");
    } else {
      Serial.println("Cannot toggle - AUTO mode active");
    }
  }
  else if (cmd == "toggle_led4") {
    if (!autoLightMode) {
      led4_state = !led4_state;
      digitalWrite(LED4_PIN, led4_state);
      Serial.println(led4_state ? "LED4 ON" : "LED4 OFF");
    } else {
      Serial.println("Cannot toggle - AUTO mode active");
    }
  }
  else if (cmd == "all_on") {
    if (!autoLightMode) {
      allLEDsOn();
      Serial.println("ALL LEDS ON");
    } else {
      Serial.println("Cannot control - AUTO mode active");
    }
  }
  else if (cmd == "all_off") {
    if (!autoLightMode) {
      allLEDsOff();
      Serial.println("ALL LEDS OFF");
    } else {
      Serial.println("Cannot control - AUTO mode active");
    }
  }
  else if (cmd == "auto_light_on") {
    autoLightMode = true;
    Serial.println("Automatic light control ENABLED");
  }
  else if (cmd == "auto_light_off") {
    autoLightMode = false;
    Serial.println("Automatic light control DISABLED");
    updateLEDs(); // Restore manual states
  }
  else if (cmd == "status") {
    Serial.print("LED1:");
    Serial.print(led1_state ? "ON" : "OFF");
    Serial.print(", LED2:");
    Serial.print(led2_state ? "ON" : "OFF");
    Serial.print(", LED3:");
    Serial.print(led3_state ? "ON" : "OFF");
    Serial.print(", LED4:");
    Serial.print(led4_state ? "ON" : "OFF");
    Serial.print(", Mode:");
    Serial.print(autoLightMode ? "AUTO" : "MANUAL");
    Serial.print(", Gas:");
    Serial.print(analogRead(GAS_SENSOR_PIN));
    Serial.print(", LDR:");
    Serial.println(digitalRead(LDR_SENSOR_PIN) == LOW ? "Light" : "Dark");
  }
  else if (cmd == "gas") {
    Serial.print("Gas sensor: ");
    Serial.println(analogRead(GAS_SENSOR_PIN));
  }
  else if (cmd == "ldr") {
    Serial.println(digitalRead(LDR_SENSOR_PIN));
  }
  else if (cmd == "help") {
    Serial.println("Available commands:");
    Serial.println("toggle_led1/2/3/4 - Toggle individual LEDs");
    Serial.println("all_on - Turn all LEDs on");
    Serial.println("all_off - Turn all LEDs off");
    Serial.println("auto_light_on - Enable automatic mode");
    Serial.println("auto_light_off - Disable automatic mode");
    Serial.println("status - Get system status");
    Serial.println("gas - Read gas sensor value");
    Serial.println("ldr - Read LDR state");
    Serial.println("help - Show this help");
  }
  else {
    Serial.println("Unknown command. Type 'help' for available commands");
  }
}
