/*
 * ============================================================================
 * ESP32-CAM HARDWARE INITIALIZATION
 * Project: A Vision-Based CNN Self-Driving Prototype
 * Function: Configures the camera pins, optimizes the frame size for CNN ingestion,
 *           and launches the background HTTP video streaming server.
 * ============================================================================
 */


#include "esp_system.h"
#include "esp_camera.h"
#include <WiFi.h>


// ============================================================================
// 1. CAMERA PIN CONFIGURATION (AI-THINKER MODEL)
// ============================================================================


#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22


// External reference to the server start function (typically defined in app_httpd.cpp)
void startCameraServer();


// ============================================================================
// 2. MAIN CAMERA INITIALIZATION FUNCTION
// ============================================================================


void CameraWebServer_init() {
  

  // --------------------------------------------------------------------------
  // Step A: Base Configuration & Pin Mapping
  // --------------------------------------------------------------------------

  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer   = LEDC_TIMER_0;
  config.pin_d0       = Y2_GPIO_NUM;
  config.pin_d1       = Y3_GPIO_NUM;
  config.pin_d2       = Y4_GPIO_NUM;
  config.pin_d3       = Y5_GPIO_NUM;
  config.pin_d4       = Y6_GPIO_NUM;
  config.pin_d5       = Y7_GPIO_NUM;
  config.pin_d6       = Y8_GPIO_NUM;
  config.pin_d7       = Y9_GPIO_NUM;
  config.pin_xclk     = XCLK_GPIO_NUM;
  config.pin_pclk     = PCLK_GPIO_NUM;
  config.pin_vsync    = VSYNC_GPIO_NUM;
  config.pin_href     = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn     = PWDN_GPIO_NUM;
  config.pin_reset    = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  
  config.frame_size   = FRAMESIZE_UXGA;
  config.pixel_format = PIXFORMAT_JPEG; // Crucial requirement for HTTP video streaming
  config.grab_mode    = CAMERA_GRAB_WHEN_EMPTY;
  config.fb_location  = CAMERA_FB_IN_PSRAM;
  config.jpeg_quality = 12;
  config.fb_count     = 1;

  // --------------------------------------------------------------------------
  // Step B: PSRAM Check & Buffer Optimization
  // --------------------------------------------------------------------------
  // If the board has external memory (PSRAM), we can use double buffering.
  // This provides a significantly smoother video stream to the Python host.

  if (config.pixel_format == PIXFORMAT_JPEG) {
    if (psramFound()) {
      config.jpeg_quality = 10;
      config.fb_count     = 2; // Enable double buffering
      config.grab_mode    = CAMERA_GRAB_LATEST;
    } else {
      // Fallback for boards without PSRAM to prevent memory crashes
      config.frame_size   = FRAMESIZE_SVGA;
      config.fb_location  = CAMERA_FB_IN_DRAM;
    }
  } else {
    config.frame_size = FRAMESIZE_240X240;
#if CONFIG_IDF_TARGET_ESP32S3
    config.fb_count = 2;
#endif
  }


  // --------------------------------------------------------------------------
  // Step C: Initialize the Hardware
  // --------------------------------------------------------------------------

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("[CAMERA ERROR] Initialization failed with error 0x%x\n", err);
    return;
  }
  
  sensor_t *s = esp_camera_sensor_get();

  // --------------------------------------------------------------------------
  // Step D: Resolution & Lens Overrides
  // --------------------------------------------------------------------------
  // FRAMESIZE_SVGA (800x600) is selected as the optimal balance point.
  // It gives the Python script enough pixels to resize down to 224x224 for the CNN
  // without losing quality, while remaining small enough to prevent Wi-Fi lag.

  s->set_framesize(s, FRAMESIZE_SVGA); 

  // Physical Lens Orientation
  s->set_vflip(s, 1);   // Flips image Up/Down (Set to 0 if your camera is mounted upside down)
  s->set_hmirror(s, 0); // Flips image Left/Right

  // --------------------------------------------------------------------------
  // Step E: Start the Video Stream Server
  // --------------------------------------------------------------------------
  // Note: Wi-Fi generation code is intentionally absent here as it is 
  // managed by the main .ino file prior to calling this initialization.

  startCameraServer();
  
  Serial.println("[CAMERA] Hardware initialized and video stream started on Port 81.");
}