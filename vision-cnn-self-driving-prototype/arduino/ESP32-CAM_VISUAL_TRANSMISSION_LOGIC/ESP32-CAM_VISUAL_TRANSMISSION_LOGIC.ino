/*
 * ============================================================================
 * ESP32-CAM VISUAL TRANSMISSION LOGIC
 * Project: A Vision-Based CNN Self-Driving Prototype
 * Function: Establishes a local Wi-Fi network, initializes the camera, 
 *           and streams video frames asynchronously to the Python host.
 * ============================================================================
 */


#include "esp_camera.h"
#include <WiFi.h>
#include "soc/soc.h"
#include "soc/rtc_cntl_reg.h"


// ============================================================================
// 1. HARDWARE & PIN CONFIGURATION
// ============================================================================


#define CAMERA_MODEL_AI_THINKER

// Serial Communication Pins (Data pipeline to Arduino UNO)
#define RXD2 14
#define TXD2 13

// Flashlight LED Configuration
#define LED_PIN 4
extern int gpLed = LED_PIN;


// ============================================================================
// 2. NETWORK CREDENTIALS (Wi-Fi Access Point)
// ============================================================================


const char* ssid     = "YOUR_WIFI_NAME";      // change before uploading
const char* password = "YOUR_WIFI_PASSWORD";  // at least 8 characters


// ============================================================================
// 3. EXTERNAL FUNCTIONS
// ============================================================================


// References the complex camera configuration located in the accompanying tab
void CameraWebServer_init();


// ============================================================================
// 4. MAIN SETUP
// ============================================================================


void setup() {
  // Disable brownout detector to prevent crash loops during sudden power spikes
  WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, 0); 

  // Initialize Serial Communications
  Serial.begin(115200);                          // Debugging (USB to Computer)
  Serial2.begin(115200, SERIAL_8N1, RXD2, TXD2); // Communication (To Arduino UNO)
  Serial.setDebugOutput(true);
  Serial.println();

  // Configure Flashlight LED via PWM (Pulse Width Modulation)
  pinMode(gpLed, OUTPUT); 
  ledcSetup(7, 5000, 8);      // Channel 7, 5000 Hz frequency, 8-bit resolution
  ledcAttachPin(gpLed, 7); 

  // Initialize the Wi-Fi Access Point
  Serial.println("[NETWORK] Starting Wi-Fi Access Point...");
  WiFi.softAP(ssid, password);
  
  // Retrieve and verify the assigned IP Address (Default is usually 192.168.4.1)
  IPAddress IP = WiFi.softAPIP();
  Serial.print("[NETWORK] Stream is Live! Target IP address: ");
  Serial.println(IP); 

  // Initialize the Camera Hardware
  // Note: Camera must be initialized AFTER the Wi-Fi network is successfully running
  Serial.println("[CAMERA] Booting optical sensor...");
  CameraWebServer_init();

  // Visual Boot Confirmation (5 Rapid Flashes)
  for (int i = 0; i < 5; i++) {
    ledcWrite(7, 10); // Turn LED on (low brightness)
    delay(50);
    ledcWrite(7, 0);  // Turn LED off
    delay(50);
  }
  
  Serial.println("[SYSTEM] Boot Sequence Complete. Waiting for Python host to connect...");
}


// ============================================================================
// 5. CONTINUOUS EXECUTION LOOP
// ============================================================================


void loop() {
  // The ESP32-CAM HTTP server runs asynchronously in the background.
  // This loop remains deliberately empty to prevent interrupting the video stream.
  // All processing is automatically handled by the background tasks spawned by CameraWebServer_init().
}