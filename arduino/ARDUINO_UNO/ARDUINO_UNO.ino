/*
 * ============================================================================
 * ARDUINO UNO MOTOR CONTROL & DISTANCE PLANNING
 * Project: A Vision-Based CNN Self-Driving Prototype
 * Function: Receives Bluetooth commands from the Python CNN, reads ultrasonic 
 *           sensor data, and executes real-time collision avoidance.
 * ============================================================================
 */


#include <SoftwareSerial.h>


// ============================================================================
// 1. HARDWARE & PIN CONFIGURATION
// ============================================================================


// Bluetooth Communication Pins
SoftwareSerial bluetooth(A5, A4); // RX, TX


// Motor Expansion Shield Pins (L293D Shift Register)
#define MOTOR_PIN   9
#define PWM1_PIN    5
#define PWM2_PIN    6
#define SHCP_PIN    2                  
#define EN_PIN      7                  
#define DATA_PIN    8                  
#define STCP_PIN    4       


// HC-SR04 Ultrasonic Sensor Pins
#define Trig_PIN    12
#define Echo_PIN    13

// TCRT5000 2-Sensor Array
#define LEFT_LINE_TRACKING      A2
#define RIGHT_LINE_TRACKING     A0


// ============================================================================
// 2. SYSTEM TUNING & GLOBAL VARIABLES
// ============================================================================


// --- Navigation Settings ---
const float CRITICAL_DISTANCE = 20.0; // Distance (cm) to trigger an emergency stop
const int BASE_CRUISE_SPEED   = 160;  // Standard forward momentum
const int MIN_SPEED_FLOOR     = 120;   // Minimum voltage to prevent heavy chassis stalling


// --- Drift Compensation ---
// Adjust these if your car naturally veers to one side.
// Example: If it veers right, increase right_offset or decrease left_offset.
const int LEFT_MOTOR_OFFSET  = 25; 
const int RIGHT_MOTOR_OFFSET = 0;


// --- Motor Direction Constants ---
const int Forward = 163;
const int Stop    = 0;


// --- State Tracking ---
String vision_status  = "NO_OBSTACLE"; 
String previous_state = "STARTUP";    
bool isSystemActive   = false;         // Safety Lock: Prevents movement until Python connects


// ============================================================================
// 3. MAIN SETUP
// ============================================================================


void setup() {
  Serial.begin(9600);     // For debugging on laptop
  bluetooth.begin(9600);  // For receiving Python commands

  // Initialize Motor Pins
  pinMode(SHCP_PIN, OUTPUT);
  pinMode(EN_PIN,   OUTPUT);
  pinMode(DATA_PIN, OUTPUT);
  pinMode(STCP_PIN, OUTPUT);
  pinMode(PWM1_PIN, OUTPUT);
  pinMode(PWM2_PIN, OUTPUT);
  

  // Initialize Ultrasonic Pins
  pinMode(Trig_PIN, OUTPUT);
  pinMode(Echo_PIN, INPUT);
  pinMode(LEFT_LINE_TRACKING, INPUT);
  pinMode(RIGHT_LINE_TRACKING, INPUT);

  // Lock motors on startup
  Motor(Stop, 0, 0);
  
  Serial.println("=======================================");
  Serial.println("[SYSTEM] FYP Prototype Initialized.");
  Serial.println("[SYSTEM] Waiting for Bluetooth 'START' handshake...");
  Serial.println("=======================================");
}


// ============================================================================
// 4. CONTINUOUS EXECUTION LOOP
// ============================================================================


void loop() {
  // A. Listen for incoming AI commands via Bluetooth
  if (bluetooth.available() > 0) {
    String incomingData = bluetooth.readStringUntil('\n'); 
    incomingData.trim(); 
    
    if (incomingData == "START") {
      isSystemActive = true;
      Serial.println("[SYSTEM] Handshake received. Vehicle UNLOCKED.");
    }

    else if (incomingData == "STOP") {
      isSystemActive = false; // Engages the safety lock
      Motor(Stop, 0, 0);         // Immediately cuts power to all motors
      Serial.println("[SYSTEM] Remote STOP received. Vehicle LOCKED.");
    }

    else if (incomingData == "OBSTACLE_DETECTED" || incomingData == "NO_OBSTACLE") {
      vision_status = incomingData;
      Serial.print("[BLUETOOTH] AI State Updated: "); 
      Serial.println(vision_status);
    }
  }

  // B. Execution Gate
  if (isSystemActive) {
    FYP_Predictive_Distance_Planning();
  } else {
    Motor(Stop, 0, 0);
  }
}


// ============================================================================
// 5. NAVIGATION & DECISION LOGIC
// ============================================================================


void FYP_Predictive_Distance_Planning() {
  float current_distance = SR04(Trig_PIN, Echo_PIN);
  int left_ir  = digitalRead(LEFT_LINE_TRACKING);
  int right_ir = digitalRead(RIGHT_LINE_TRACKING);

  // ---------------------------------------------------------
  // PRIORITY 1: EMERGENCY BRAKING (Crash Prevention)
  // ---------------------------------------------------------
  if (vision_status == "OBSTACLE_DETECTED" && current_distance > 0 && current_distance <= CRITICAL_DISTANCE) {
    Motor(Stop, 0, 0); 
    
    if (previous_state != "STOPPED") {
      Serial.println("[NAVIGATION] Critical distance reached. BRAKES APPLIED!");
      previous_state = "STOPPED";
    }
    return; // EXIT FUNCTION IMMEDIATELY - Do not process steering!
  }

  // ---------------------------------------------------------
  // PRIORITY 2: DETERMINE TARGET SPEED (Based on AI Vision)
  // ---------------------------------------------------------
  int active_base = BASE_CRUISE_SPEED;
  int active_min  = MIN_SPEED_FLOOR;

  if (vision_status == "OBSTACLE_DETECTED") {
    // Obstacle is far away. Drop speeds to creep forward safely!
    active_base = MIN_SPEED_FLOOR; 
    active_min  = 0; // Allow the pivoting wheel to completely stop for tighter low-speed turns
    
    if (previous_state != "SLOWING") {
      Serial.println("[NAVIGATION] Obstacle ahead. Creeping forward & tracking lanes...");
      previous_state = "SLOWING";
    }
  } else {
    // Path is clear. Run at full track speed!
    if (previous_state != "TRACKING") {
      Serial.println("[NAVIGATION] Path clear. Normal speed tracking.");
      previous_state = "TRACKING";
    }
  }

  // ---------------------------------------------------------
  // PRIORITY 3: LANE TRACKING STEERING (Based on IR Sensors)
  // ---------------------------------------------------------
  // Dark Grey = HIGH (1) | Bright White = LOW (0)
  
  if (left_ir == HIGH && right_ir == HIGH) {
    // Both sensors on dark grey -> Go Straight
    Motor(Forward, active_base, active_base); 
  } 
  else if (left_ir == LOW && right_ir == HIGH) {
    // Left sensor touched white line -> Steer Right!
    Motor(Forward, active_base, active_min);  
  } 
  else if (left_ir == HIGH && right_ir == LOW) {
    // Right sensor touched white line -> Steer Left!
    Motor(Forward, active_min, active_base);  
  } 
  else {
    // Both sensors see white (End of track) -> Go Straight
    Motor(Forward, active_base, active_base); 
  }
}


// ============================================================================
// 6. LOW-LEVEL HARDWARE DRIVERS
// ============================================================================


/*
 * Motor Control Function
 * Manages the L293D shift register and applies drift compensation
 */
void Motor(int Dir, int Left_Speed, int Right_Speed) {
  digitalWrite(EN_PIN, LOW);
  

  // Apply drift offsets independently
  int final_left  = Left_Speed - LEFT_MOTOR_OFFSET;
  int final_right = Right_Speed - RIGHT_MOTOR_OFFSET;

  // Prevent speeds from dropping below 0 due to offsets
  if (final_left < 0) final_left = 0;
  if (final_right < 0) final_right = 0;

  // Send speed to PWM pins
  analogWrite(PWM1_PIN, final_left);
  analogWrite(PWM2_PIN, final_right);

  // Shift out direction data to the motor driver
  digitalWrite(STCP_PIN, LOW);
  shiftOut(DATA_PIN, SHCP_PIN, MSBFIRST, Dir);
  digitalWrite(STCP_PIN, HIGH);
}

/*
 * Ultrasonic Sensor Driver
 * Triggers an acoustic pulse and calculates distance in centimeters
 */
float SR04(int Trig, int Echo) {
  digitalWrite(Trig, LOW);
  delayMicroseconds(2);
  
  digitalWrite(Trig, HIGH);
  delayMicroseconds(10);
  
  digitalWrite(Trig, LOW);
  
  // Calculate distance based on the speed of sound
  float distance = pulseIn(Echo, HIGH) / 58.00;
  
  delay(10); // Small delay to prevent acoustic bouncing
  return distance;
}