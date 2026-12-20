/*
  SafeCross sensing pod firmware (ESP32 DevKit V1)
  Libraries: PubSubClient, ArduinoJson (v7), LiquidCrystal_I2C. ESP-NOW is built into the ESP32 core.
  Pins match the circuit diagram.

  Pod -> Pi   safecross/pod/<id>/telemetry  {dist_cm, speed_cms, arrivals_10s, peer_arrivals, dup}
  Pod -> Pi   safecross/request             {pod}
  Pi  -> Pod  safecross/cmd/<id>            {veh:G|A|R|B, ped:W|C|F, wait:int, req:0|1}
  Pod <-> Pod ESP-NOW broadcast of arrivals + speed (traffic-state sync)
  Fail-safe: if the Pi goes silent, vehicles get flashing amber and pedestrians stay on red.
*/
#include <WiFi.h>
#include <esp_now.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include "config.h"

constexpr uint8_t PIN_TRIG = 5, PIN_ECHO = 18, PIN_BTN = 4, PIN_BUZ = 23;
constexpr uint8_t PIN_VR = 25, PIN_VA = 26, PIN_VG = 27, PIN_PR = 32, PIN_PG = 33;

LiquidCrystal_I2C lcd(0x27, 16, 2);
WiFiClient net;
PubSubClient mqtt(net);
String tTel, tCmd;
const char* tReq = "safecross/request";
const uint8_t BCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

// ---- state received from the Pi ----
char vehState = 'B', pedState = 'W';
int waitS = 0;
bool reqPending = false;
unsigned long lastCmd = 0;
bool blinkOn = false;

// ---- vehicle sensing ----
float lastDist = -1, speedCms = 0, distNow = -1;
unsigned long lastDistT = 0, arrivals[32];
uint8_t nArr = 0, peerArrivals = 0;
int16_t peerSpeed = 0;
bool present = false;
uint16_t dupPresses = 0;

typedef struct { uint8_t pod; uint8_t arrivals; int16_t speed; } PeerMsg;

// ---- buzzer (non-blocking) ----
unsigned long buzUntil = 0;
void beep(unsigned ms) { digitalWrite(PIN_BUZ, HIGH); buzUntil = millis() + ms; }
void serviceBuzzer() { if (buzUntil && millis() > buzUntil) { digitalWrite(PIN_BUZ, LOW); buzUntil = 0; } }

float readDistanceCm() {
  digitalWrite(PIN_TRIG, LOW); delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  unsigned long d = pulseIn(PIN_ECHO, HIGH, 25000UL);   // ~4.3 m max
  return d == 0 ? -1.0f : d * 0.0343f / 2.0f;
}

uint8_t arrivalsInWindow(unsigned long now) {
  uint8_t k = 0;
  for (uint8_t i = 0; i < nArr; i++) if (now - arrivals[i] <= WINDOW_MS) arrivals[k++] = arrivals[i];
  nArr = k; return nArr;
}

void sampleTraffic(unsigned long now) {
  distNow = readDistanceCm();
  if (distNow > 0 && lastDist > 0) {
    float dt = (now - lastDistT) / 1000.0f;
    float v = (lastDist - distNow) / dt;                 // positive = approaching
    speedCms = 0.7f * speedCms + 0.3f * v;
  } else if (distNow < 0) speedCms *= 0.8f;
  lastDist = distNow; lastDistT = now;
  bool near = distNow > 0 && distNow < DETECT_CM;
  if (near && !present) { present = true; if (nArr < 32) arrivals[nArr++] = now; }
  if (present && (distNow < 0 || distNow > DETECT_CM + 20)) present = false;   // hysteresis
}

// ---- pedestrian button ----
bool btnPrev = HIGH; unsigned long btnT = 0;
void handleButton(unsigned long now) {
  bool b = digitalRead(PIN_BTN);
  if (b != btnPrev && now - btnT > 40) {
    btnT = now; btnPrev = b;
    if (b == LOW) {
      if (!reqPending) {                                // first press = one request
        reqPending = true;
        JsonDocument d; d["pod"] = POD_ID;
        char buf[48]; serializeJson(d, buf); mqtt.publish(tReq, buf);
        beep(150);
      } else { dupPresses++; beep(25); }                // repeat presses are ignored
    }
  }
}

// ---- outputs ----
void applyOutputs() {
  bool r = false, a = false, g = false;
  switch (vehState) { case 'G': g = true; break; case 'A': a = true; break; case 'R': r = true; break; default: a = blinkOn; }
  bool pr = false, pg = false;
  switch (pedState) { case 'C': pg = true; break; case 'F': pg = blinkOn; break; default: pr = true; }
  digitalWrite(PIN_VR, r); digitalWrite(PIN_VA, a); digitalWrite(PIN_VG, g);
  digitalWrite(PIN_PR, pr); digitalWrite(PIN_PG, pg);
}

void lcdLine(uint8_t row, const String& s) {
  String t = s; while (t.length() < 16) t += ' ';
  lcd.setCursor(0, row); lcd.print(t.substring(0, 16));
}

void updateLcd(unsigned long now) {
  static unsigned long last = 0; if (now - last < 250) return; last = now;
  char l1[20], l2[20];
  if (now - lastCmd > FAILSAFE_MS) snprintf(l1, 20, "OFFLINE SAFEMODE");
  else if (pedState == 'C') snprintf(l1, 20, "CROSS NOW  %2ds", waitS);
  else if (pedState == 'F') snprintf(l1, 20, "CLEARING   %2ds", waitS);
  else if (reqPending && waitS > 0) snprintf(l1, 20, "WAIT %2d s", waitS);
  else if (reqPending) snprintf(l1, 20, "REQUEST SENT");
  else snprintf(l1, 20, "PRESS TO CROSS");
  snprintf(l2, 20, "Veh/10s %2d|%2d", arrivalsInWindow(now), peerArrivals);
  lcdLine(0, l1); lcdLine(1, l2);
}

// ---- networking ----
void onMsg(char* topic, byte* p, unsigned int len) {
  JsonDocument d;
  if (deserializeJson(d, p, len)) return;
  const char* v = d["veh"] | "B"; const char* pd = d["ped"] | "W";
  vehState = v[0]; pedState = pd[0]; waitS = d["wait"] | 0;
  reqPending = (d["req"] | 0) != 0; lastCmd = millis();
}

#if ESP_ARDUINO_VERSION_MAJOR >= 3
void onPeer(const esp_now_recv_info_t*, const uint8_t* data, int len) {
#else
void onPeer(const uint8_t*, const uint8_t* data, int len) {
#endif
  if (len != sizeof(PeerMsg)) return;
  PeerMsg m; memcpy(&m, data, sizeof(m));
  if (m.pod == (uint8_t)POD_ID[0]) return;
  peerArrivals = m.arrivals; peerSpeed = m.speed;
}

void connectNet() {
  if (WiFi.status() != WL_CONNECTED) {
    WiFi.begin(WIFI_SSID, WIFI_PASS);
    unsigned long t0 = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - t0 < 8000) { delay(200); }
  }
  if (WiFi.status() == WL_CONNECTED && !mqtt.connected()) {
    if (mqtt.connect((String("safecross-pod-") + POD_ID).c_str())) mqtt.subscribe(tCmd.c_str());
  }
}

void setup() {
  Serial.begin(115200);
  uint8_t outs[] = {PIN_TRIG, PIN_BUZ, PIN_VR, PIN_VA, PIN_VG, PIN_PR, PIN_PG};
  for (uint8_t p : outs) pinMode(p, OUTPUT);
  pinMode(PIN_ECHO, INPUT); pinMode(PIN_BTN, INPUT_PULLUP);
  Wire.begin(21, 22); lcd.init(); lcd.backlight(); lcdLine(0, "SafeCross Pod"); lcdLine(1, String("ID ") + POD_ID);
  tTel = String("safecross/pod/") + POD_ID + "/telemetry";
  tCmd = String("safecross/cmd/") + POD_ID;
  WiFi.mode(WIFI_STA);
  mqtt.setServer(MQTT_HOST, MQTT_PORT); mqtt.setCallback(onMsg); mqtt.setBufferSize(512);
  connectNet();
  if (esp_now_init() == ESP_OK) {
    esp_now_register_recv_cb(onPeer);
    esp_now_peer_info_t peer = {}; memcpy(peer.peer_addr, BCAST, 6); peer.channel = 0; peer.encrypt = false;
    esp_now_add_peer(&peer);
  }
  lastCmd = 0; applyOutputs();
}

void loop() {
  unsigned long now = millis();
  static unsigned long tSense = 0, tTelem = 0, tBlink = 0, tNet = 0, tPeer = 0, tTick = 0;

  if (now - tNet > 3000) { tNet = now; if (!mqtt.connected() || WiFi.status() != WL_CONNECTED) connectNet(); }
  mqtt.loop();

  if (now - tSense >= 100) { tSense = now; sampleTraffic(now); }
  if (now - tBlink >= 400) { tBlink = now; blinkOn = !blinkOn; }

  bool offline = (now - lastCmd > FAILSAFE_MS);
  if (offline) { vehState = 'B'; pedState = 'W'; reqPending = false; }   // fail-safe: flashing amber, pedestrians wait

  handleButton(now);
  applyOutputs();
  updateLcd(now);

  unsigned gap = pedState == 'F' ? 250 : 500;            // audible crossing cue (accessibility)
  if (!offline && (pedState == 'C' || pedState == 'F') && now - tTick >= gap) { tTick = now; beep(40); }
  serviceBuzzer();

  if (now - tTelem >= 500 && mqtt.connected()) {
    tTelem = now;
    JsonDocument d;
    d["pod"] = POD_ID; d["dist_cm"] = distNow; d["speed_cms"] = speedCms;
    d["arrivals_10s"] = arrivalsInWindow(now); d["peer_arrivals"] = peerArrivals; d["dup"] = dupPresses;
    char buf[200]; serializeJson(d, buf); mqtt.publish(tTel.c_str(), buf);
  }
  if (now - tPeer >= 1000) {
    tPeer = now;
    PeerMsg m = {(uint8_t)POD_ID[0], arrivalsInWindow(now), (int16_t)speedCms};
    esp_now_send(BCAST, (uint8_t*)&m, sizeof(m));
  }
}
