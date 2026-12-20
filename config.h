#pragma once
// ---- Per-pod settings: flash the same sketch to both pods, change POD_ID ----
#define POD_ID        "A"            // "A" (left of crosswalk) or "B" (right)
#define WIFI_SSID     "YOUR_WIFI"
#define WIFI_PASS     "YOUR_PASSWORD"
#define MQTT_HOST     "192.168.1.50" // Raspberry Pi running mosquitto
#define MQTT_PORT     1883
#define DETECT_CM     150            // vehicle counted when closer than this (model-scale prototype)
#define WINDOW_MS     10000UL        // arrivals are counted over a sliding 10 s window
#define FAILSAFE_MS   5000UL         // no command from the Pi for this long -> safe mode
