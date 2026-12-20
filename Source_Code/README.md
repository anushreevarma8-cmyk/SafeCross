# SafeCross prototype code

```
esp32_pod/   Arduino sketch for the two sensing pods (same code, change POD_ID in config.h)
pi/          Raspberry Pi 3B+ software: engine, scheduler, forecaster, vision, ANPR, FASTag (mock)
```

## How it fits together
```
Pod A / Pod B (ESP32)  --MQTT/Wi-Fi-->  Raspberry Pi
  HC-SR04 density+speed                   engine.py   state machine + MQTT
  button, LCD, LEDs, buzzer               scheduler.py  picks the safest crossing window
  <--- ESP-NOW pod<->pod --->             predictor.py  XGBoost + LSTM forecast (fallback: trend)
                                          vision_service.py  YOLO+OpenCV, red-light capture, ANPR
                                          fastag.py   penalty client (MOCK until legally authorised)
```
Pins match the circuit diagram: TRIG 5, ECHO 18, BUTTON 4, BUZZER 23, vehicle R/A/G 25/26/27,
pedestrian R/G 32/33, LCD I2C SDA 21 / SCL 22.

## 1. Try it with no hardware (2 minutes)
```bash
cd pi
pip install numpy
python simulate_pods.py          # prints the full crossing cycle and checks the 45 s wait cap
```

## 2. Raspberry Pi setup
```bash
sudo apt install mosquitto mosquitto-clients
sudo systemctl enable --now mosquitto      # allow LAN clients: add "listener 1883" + "allow_anonymous true" to a conf.d file for the demo
cd pi && pip install -r requirements.txt
python engine.py                           # terminal 1
python vision_service.py                   # terminal 2 (needs the camera)
mosquitto_sub -t 'safecross/#' -v          # watch every message
```
Set `MQTT_HOST` in `pi/config.py` if the broker runs on another machine.

## 3. Train the forecasting models (optional but matches the deck)
```bash
python train_models.py --synthetic         # demo data; later use: --csv data/density_log.csv
```
Copy the `models/` folder next to `engine.py`. Without it the engine uses a trend fallback.
Train on a laptop; the Pi 3B+ only runs XGBoost comfortably (LSTM is optional there).

## 4. Flash the pods
Arduino IDE, board "ESP32 Dev Module". Libraries: PubSubClient, ArduinoJson (v7), LiquidCrystal_I2C.
Edit `config.h` (Wi-Fi, Pi IP, `POD_ID` "A" or "B"), upload to each ESP32.
Ultrasonic range is ~4 m, so on the model crossing it counts model vehicles passing within `DETECT_CM`.

## Safety behaviour
- Pods lose contact with the Pi for 5 s: vehicles flash amber, pedestrians stay on red.
- Repeat presses are ignored; the other pod's press is merged into the same window.
- A pedestrian never waits longer than `MAX_WAIT_S` (45 s).
- Traffic is released only after the crosswalk is verified clear (or a 5 s timeout).

## Notes
- Not tested on hardware: tune `DETECT_CM`, `PX_PER_M`, `STOP_LINE_Y`, `CROSSWALK_ROI` on your setup.
- Auto-fines need legal approval, so `fastag.py` only logs a challan; swap in an authorised client later.
