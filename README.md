# PulseBeep heart rate monitor

A MicroPython-based heart rate and HRV (Heart Rate Variability) monitoring device built on the Raspberry Pi Pico. The device measures PPIs (Peak-to-Peak Intervals) via a sensor, computes HRV metrics locally, and optionally sends data to Kubios HRV cloud for advanced analysis.

---

## Overview

The device provides a rotary-encoder-driven menu system on an OLED display, supporting the following modes:

- **Heart Rate Measurement** — Samples pulse data and displays BPM in real time.
- **HRV Analysis** — Calculates and displays RMSSD, SDNN, mean PPI, and BPM locally.
- **Kubios Cloud Analysis** — Sends filtered PPI data to Kubios HRV via MQTT over WiFi for advanced analysis.
- **History** — Browse and review previously saved measurements.
- **Settings** — Switch between users and check WiFi connectivity.

User profiles are fetched from Kubios at startup over WiFi. If no connection is available, the device still supports local measurement and history browsing.

---

## Setup

### Requirements

- Raspberry Pi Pico W
- MicroPython firmware
- OLED display 
- Rotary encoder + 2 push buttons
- Pulse sensor

### Project Files

Ensure the following files are present on the Pico:

| File | Description |
|------|-------------|
| `main.py` | Starts the program, makes device work |
| `menu.py` | Main menu state machine and UI logic |
| `display.py` | OLED display driver and screen layouts |
| `sampling.py` | PPI data sampling from the pulse sensor |
| `processing.py` | HRV metric calculations (BPM, RMSSD, SDNN, mean PPI) |
| `connection.py` | WiFi and MQTT/Kubios connection handling |
| `storage.py` | Local data storage and history management |
| `fifo.py` | FIFO buffer for encoder interrupt handling |
| `config.py` | WiFi credentials and MQTT broker settings |
| `pico-test` | Includes the fifo.py, filefifo.py, led.py, piotimer.py, and ssd1306.mpy libraries |
| `kubios_response.json` | The file where the history of Kubios data will be saved |

### Configuration

Edit `config.py` before deploying:

```python
ssid = "YOUR_WIFI_SSID"
password = "YOUR_WIFI_PASSWORD"
brokerIp = "YOUR_MQTT_BROKER_IP"
brokerPort = 21883
```

Install users by running the following block of code once on the bottom of the connection.py file, and delete it afterwards:

```python
try:
    wlan = Wifi(config.ssid, config.password)
    realWlan = wlan.connectWifi()
except Exception as e:
    print(f"Failed to connect to WiFi: {e}")
else:
    if not realWlan == None:
        mqttClient = MqttKubios(config.brokerIp, config.brokerPort, None, None)
        mqttClient.createPatients(realWlan)
```


### Flashing & Running

1. Flash MicroPython onto the Pico W if not already done.
2. Copy all project files to the Pico (e.g. using Thonny).
3. Run `main.py` as the main entry point or wait till it auto-starts on boot.

### Navigation

| Control | Action |
|--------|--------|
| Rotate encoder | Scroll through menu options |
| Press encoder button | Select / confirm |
| Press return button | Go back to main menu |

---

## Team

A team project at Metropolia University of Applied Sciences, originally developed on GitLab.

@hjrikardsen · @maria-mazaeva · @NikaDeg · hannajr

**My part (NikaDeg):** the menu screens and display layouts, the measurement history view with scrolling, interrupting sampling, and refactoring the main logic into a class.
