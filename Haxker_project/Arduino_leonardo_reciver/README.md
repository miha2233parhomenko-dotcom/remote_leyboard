# Haxker_project

## Overview

This project implements a wireless bridge for transmitting keyboard keystrokes from a computer to an Arduino Leonardo via Bluetooth. The system consists of two Arduino boards connected through HC-05 modules and a Python script that captures keyboard input on the PC.

## Project Purpose

- Python script captures keyboard input on the PC
- Arduino Nano (Master) receives data via USB and transmits it via Bluetooth
- Arduino Leonardo (Slave) receives data via Bluetooth and emulates keyboard input
- Supports all printable characters: letters (English), digits, punctuation marks

## Components

| Component | Quantity | Role |
|-----------|----------|------|
| Arduino Nano | 1 | Master (transmitter) |
| Arduino Leonardo | 1 | Slave (receiver + keyboard) |
| Bluetooth module HC-05 | 2 | One Master, one Slave |
| Jumper wires (female-to-female) | 8-10 pcs | For connections |
| USB cables | 2 pcs | For power and programming |

## Wiring Diagram

### 1. Arduino Nano (Master) + HC-05 (Master)

**Connection Table:**

| HC-05 Pin | Arduino Nano Pin |
|-----------|------------------|
| VCC       | 5V               |
| GND       | GND              |
| TX        | RX (D10)          |
| RX        | TX (D11)          |

### 2. Arduino Leonardo (Slave) + HC-05 (Slave)

**Connection Table:**

| HC-05 Pin | Arduino Leonardo Pin  |
|-----------|-----------------------|
| VCC       | 5V                    |
| GND       | GND                   |
| TX        | RX1 (D10)             |
| RX        | TX1 (D11)             |

> Important: Use hardware UART on both boards (Serial1) for reliable operation.

## Data Transfer Protocol

- Format: Text strings
- Delimiter: `\n` (newline character)
- Baud rate: 9600
- Encoding: ASCII

## HC-05 Configuration

### Configure as Master (Arduino Nano)

Upload a sketch to send AT commands to configure HC-05 as Master:
AT
AT+ROLE=1 // Master
AT+CMODE=1 // Any address
AT+UART=9600,0,0
AT+INIT


### Configure as Slave (Arduino Leonardo)

Upload a sketch to send AT commands to configure HC-05 as Slave:
AT
AT+ROLE=0 // Slave
AT+UART=9600,0,0
AT+ADDR? // Shows MAC address

text

### Pairing Master and Slave

1. Record the Slave MAC address (output from `AT+ADDR?`)
2. On the Master, send the command:
AT+BIND=xxxx,xx,xxxxxx

(replace with Slave MAC address in format 1234,56,abcdef)

## Project Launch

### Step-by-Step Instructions

1. **Configure HC-05**
- Configure one module as Master (Arduino Nano)
- Configure the second as Slave (Arduino Leonardo)
- Pair them using AT commands

2. **Upload Sketches**
- Upload sketch for Nano (Master) - receives data from USB and forwards to HC-05
- Upload sketch for Leonardo (Slave) - receives data from HC-05 and emulates keyboard
- Important: Disconnect RX/TX wires from HC-05 during upload

3. **Connect Hardware**
- Connect HC-05 to Nano according to wiring diagram
- Connect HC-05 to Leonardo according to wiring diagram
- Power both boards

4. **Verify Bluetooth Connection**
- LED indicators on HC-05 should blink with ~2 second interval
- Rapid blinking indicates modules are not paired

5. **Run Python Script**
- Set correct COM port in the script
- Install dependencies: `pip install pynput pyserial`
- Run script: `python bridge.py`
- Start typing

## Troubleshooting

| Problem | Solution |
|---------|----------|
| HC-05 not pairing | Verify role settings (Master/Slave) and MAC address |
| Data not transmitting | Check baud rate (9600) on all devices |
| Leonardo not typing | Ensure Keyboard library is included in the sketch |
| Python cannot open port | Close Serial Monitor in Arduino IDE |
| | On Linux: `sudo chmod 666 /dev/ttyUSB*` |
| | Verify correct COM port |
| Characters duplicated | Add small delay in Python script after sending |
| Special keys not working | Add them to the special keys dictionary in Python script |
| Arduino not responding | Check power supply and wiring connections |

## Technical Specifications

| Parameter | Value |
|-----------|-------|
| Transmission speed | 9600 baud |
| Transmission latency | < 50 ms |
| Maximum string length | 255 characters |
| Power supply | 5V (via USB) |
| Current consumption | ~50 mA |

## Notes

- Project supports only English characters (ASCII)
- Russian or other non-ASCII characters require additional encoding
- Use quality jumper wires for HC-05 connections
- Restart both boards if communication fails