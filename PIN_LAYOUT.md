# Heltec WiFi LoRa 32 V4 - Pin Layout

**Board:** Heltec WiFi LoRa 32 V4.2.0
**MCU:** ESP32-S3R2
**LoRa:** SX-1262
**OLED:** SSD1315 (0.96", 128x64)
**Source:** Official Heltec datasheet V4.2.0

---

## Pin Headers

### Header J2 (Right Side) - 18 Pins

Pin layout from top to bottom when board is oriented with USB on the left:

| Pin | Name | GPIO | Function | Notes |
|-----|------|------|----------|-------|
| 1   | GND  | -    | Ground   | |
| 2   | 5V   | -    | 5V Power Supply | USB/Solar input |
| 3   | Ve   | -    | 3.3V Output | 500mA max |
| 4   | Ve   | -    | 3.3V Output | 500mA max |
| 5   | RX   | 44   | U0RXD | UART0 RX |
| 6   | TX   | 43   | U0TXD | UART0 TX |
| 7   | RST  | -    | CHIP_PU, Reset Button | |
| 8   | 0    | 0    | PRG Button | Programming mode |
| 9   | 36   | 36   | Vext_Ctrl, SPIIO7, FSPICLK | External power control |
| 10  | 35   | 35   | LED, SPIIO6, FSPID | Onboard LED |
| 11  | 34   | 34   | SPIIO5, FSPICS0 | |
| 12  | 33   | 33   | SPIIO4, FSPIHD | |
| 13  | 47   | 47   | SPICLK_P_DIFF | |
| 14  | 48   | 48   | SPICLK_N_DIFF | |
| 15  | 26   | 26   | SPICS1 | |
| 16  | 21   | 21   | OLED RST | OLED reset pin (RTC capable) |
| 17  | 20   | 20   | U1CTS, ADC2_CH9, USB_D+ | USB data, ADC, RTC capable |
| 18  | 19   | 19   | U1RTS, ADC2_CH8, USB_D- | USB data, ADC, RTC capable |

### Header J3 (Left Side) - 18 Pins

Pin layout from top to bottom when board is oriented with USB on the left:

| Pin | Name | GPIO | Function | Notes |
|-----|------|------|----------|-------|
| 1   | GND  | -    | Ground   | |
| 2   | 3V3  | -    | 3.3V Power Supply | |
| 3   | 3V3  | -    | 3.3V Power Supply | |
| 4   | 37   | 37   | ADC Ctrl, SPIDQS, FSPIQ | ADC enable (pull high for battery voltage reading) |
| 5   | 46   | 46   | GPIO46 | |
| 6   | 45   | 45   | GPIO45 | |
| 7   | 42   | 42   | MTMS, GNSS_RST | JTAG, GNSS reset |
| 8   | 41   | 41   | MTDI, GNSS_PPS | JTAG, GNSS pulse-per-second |
| 9   | 40   | 40   | MTDO, GNSS_Wakeup | JTAG, GNSS wakeup |
| 10  | 39   | 39   | MTCK, GNSS_TX | JTAG, GNSS UART TX |
| 11  | 38   | 38   | FSPIWP, GNSS_RX | Flash WP, GNSS UART RX |
| 12  | 1    | 1    | **VBAT_Read**, ADC1_CH0, TOUCH1 | Battery voltage monitor (RTC capable) |
| 13  | 2    | 2    | ADC1_CH1, TOUCH2 | ADC, Touch sensor (RTC capable) |
| 14  | 3    | 3    | ADC1_CH2, TOUCH3 | ADC, Touch sensor (RTC capable) |
| 15  | 4    | 4    | ADC1_CH3, TOUCH4 | ADC, Touch sensor (RTC capable) |
| 16  | 5    | 5    | ADC1_CH4, TOUCH5 | **UP Button** (RTC capable) |
| 17  | 6    | 6    | ADC1_CH5, TOUCH6 | **DOWN Button** (RTC capable) |
| 18  | 7    | 7    | ADC1_CH6, TOUCH7, VFEM_Control | **SELECT Button** (RTC capable) |

### Additional Internal Pins (Not on Headers)

| GPIO | Function |
|------|----------|
| 18   | OLED_SCL (I2C Clock) |
| 17   | OLED_SDA (I2C Data) |
| 16   | XTAL_32K_N |
| 15   | XTAL_32K_P |

---

## Pocket Ranger Button Assignments

**Updated for ESP32-S3 compatibility** (GPIO 25 and 27 don't exist on ESP32-S3)

| Button | GPIO | Header | Pin | Wire Color Suggestion | Pull-up/down |
|--------|------|--------|-----|----------------------|--------------|
| UP     | 5    | J3     | 16  | Blue                 | Internal pull-up |
| DOWN   | 6    | J3     | 17  | Green                | Internal pull-up |
| SELECT | 7    | J3     | 18  | Yellow               | Internal pull-up |
| GND    | -    | J3/J2  | 1   | Black                | Common ground |

**Wiring:** Buttons connect between GPIO and GND (active-low configuration)

**Old pins (incorrect for V4):**
- ~~UP: GPIO 25~~ (doesn't exist on ESP32-S3)
- ~~SELECT: GPIO 27~~ (doesn't exist on ESP32-S3)

---

## OLED Display Connection

| Function | GPIO | Notes |
|----------|------|-------|
| SDA      | 17   | I2C Data (internal connection) |
| SCL      | 18   | I2C Clock (internal connection) |
| RST      | 21   | Reset (J2 pin 16) |
| VCC      | 3.3V | Internal power |
| GND      | GND  | Internal ground |

---

## Power Supply Options

1. **USB Type-C:** 5V @ 500mA minimum
2. **Lithium Battery:** 3.3-4.2V @ 250mA minimum (SH1.25-2P connector)
3. **Solar Panel:** 5V (SH1.25-2P connector)
4. **5V Pin:** J2 pin 2 (4.7-6V @ 500mA)
5. **3V3 Pin:** J3 pins 2-3 (2.7-3.5V @ 150mA)

**Note:** Do NOT connect USB and 5V pin simultaneously!

---

## Battery Voltage Reading

To read the lithium battery voltage:
1. Pull GPIO37 (ADC Ctrl) HIGH
2. Read ADC1_CH0 (GPIO1)
3. Calculate: `VBAT = (ADC_reading / 4095) * 3.3V * (100+390)/100 = ADC_reading * 0.00392V`

---

## External Power Control (Vext)

GPIO36 controls the Vext pins (J2 pins 3-4):
- Pull GPIO36 **LOW** to enable 3.3V output (500mA max)
- Pull GPIO36 **HIGH** to disable output (power saving)

---

## Key Differences from V3

1. **MCU:** ESP32 → ESP32-S3R2 (no GPIO 25, 27, 28, 29, 30, 31)
2. **Memory:** Added 2MB PSRAM, 16MB Flash
3. **Power:** Optimized battery management
4. **Interfaces:** Added GNSS connector (SH1.25-8P)
5. **Solar:** Added solar panel connector (SH1.25-2P)
6. **LoRa:** Increased TX power to 28dBm (high-power variant)

---

## Important Notes

- **GPIO 25 and 27 do NOT exist on ESP32-S3!** Old ESP32 code must be updated.
- All RTC-capable GPIOs (1-7, 16-21) can wake from deep sleep
- Touch sensors available on GPIOs 1-7
- ADC1 channels available on GPIOs 1-7
- ADC2 channels available on GPIOs 19-20 (but unavailable when WiFi is active)
- Maximum GPIO current: 40mA per pin
- Recommended GPIO current: 20mA per pin for reliability

---

## Reference Documents

- Heltec WiFi LoRa 32 V4.2.0 Datasheet (September 2025)
- ESP32-S3 MCU Datasheet
- Pin layout diagram: Page 7 of datasheet
- Pin descriptions: Pages 8-9 of datasheet

---

**Last Updated:** March 10, 2026
**Verified Against:** WiFi_LoRa_32_V4.2.0.pdf
