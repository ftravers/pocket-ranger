# Pin Layout Update Summary

**Date:** March 10, 2026
**Source:** Heltec WiFi LoRa 32 V4.2.0 Official Datasheet

---

## Changes Made

### 1. Corrected Pin Definitions in `ssd1306_viewer.py`

#### Header J3 (Left Side)
**Old (Incorrect):**
```python
left_pins = [
    "GND", "NC", "3V3", "3V3", "NC", "ADC", "FEM_PA", "NC",
    "RST", "PPS", "Wake", "TX", "RX", "TCH1",
    "FEM_EN", "TCH3", "TCH4", "TCH8"
]
```

**New (Correct - from datasheet):**
```python
left_pins = [
    "GND", "3V3", "3V3", "IO37", "IO46", "IO45",
    "IO42", "IO41", "IO40", "IO39", "IO38", "IO1",
    "IO2", "IO3", "IO4", "IO5", "IO6", "IO7"
]
```

#### Header J2 (Right Side)
**Old (Incorrect):**
```python
right_pins = [
    "GND", "NC", "5V", "5V", "Vin", "Vin", "RXD0", "TXD0",
    "RST", "IO0", "IO36", "IO35", "IO34", "IO33",
    "IO47", "IO48", "IO26", "IO21"
]
```

**New (Correct - from datasheet):**
```python
right_pins = [
    "GND", "5V", "Ve", "Ve", "RX", "TX",
    "RST", "IO0", "IO36", "IO35", "IO34", "IO33",
    "IO47", "IO48", "IO26", "IO21", "IO20", "IO19"
]
```

### 2. Updated Button GPIO Assignments

**Critical Issue:** GPIO 25 and 27 do NOT exist on ESP32-S3!

**Old (Invalid for ESP32-S3):**
```python
BTN_UP = 25      # ❌ Doesn't exist on ESP32-S3
BTN_DOWN = 26    # ✓ Valid
BTN_SELECT = 27  # ❌ Doesn't exist on ESP32-S3
```

**New (Valid for ESP32-S3):**
```python
BTN_UP = 5       # GPIO5 - J3 pin 16
BTN_DOWN = 6     # GPIO6 - J3 pin 17
BTN_SELECT = 7   # GPIO7 - J3 pin 18
```

**Benefits of new pin selection:**
- All three pins are adjacent (J3 pins 16-18)
- Simpler wiring - all on the same header
- All have ADC and touch sensor capabilities
- All are RTC-capable for deep sleep wake-up

### 3. Updated Wire Routing

Updated GPIO pin mapping for visual wire display:

**Old:**
```python
gpio_pin_mapping = {
    25: {"pin_index": 16, "label": "IO26", "side": "top", "offset": 0},
    26: {"pin_index": 16, "label": "IO26", "side": "top", "offset": 1},
    27: {"pin_index": 16, "label": "IO26", "side": "top", "offset": 2},
}
```

**New:**
```python
gpio_pin_mapping = {
    5: {"pin_index": 15, "label": "IO5", "side": "top", "offset": 0},
    6: {"pin_index": 16, "label": "IO6", "side": "top", "offset": 1},
    7: {"pin_index": 17, "label": "IO7", "side": "top", "offset": 2},
}
```

---

## Files Modified

1. **`ssd1306_viewer.py`**
   - Lines 48-53: Button GPIO definitions
   - Lines 267-279: Pin header definitions
   - Line 293: Active pin highlighting
   - Lines 336-340: GPIO pin mapping

2. **`PIN_LAYOUT.md`** _(created)_
   - Complete pin reference from official datasheet
   - Button assignment table
   - Power supply information
   - Battery voltage reading instructions
   - Migration notes from V3

3. **`PIN_UPDATE_SUMMARY.md`** _(this file)_
   - Change documentation
   - Before/after comparisons

---

## Next Steps

### For Python Viewer
- ✅ Pin layout corrected
- ✅ Button GPIOs updated to valid ESP32-S3 pins
- ✅ Wire routing updated
- ⏳ Test viewer with QEMU emulator

### For ESP32 Firmware
The firmware at `pocket-ranger-espidf/main/main.c` also needs to be updated:

**Current (line 27-29):**
```c
#define BTN_UP     25  // ❌ Invalid for ESP32-S3
#define BTN_DOWN   26  // ✓ Valid
#define BTN_SELECT 27  // ❌ Invalid for ESP32-S3
```

**Should be changed to:**
```c
#define BTN_UP     5   // GPIO5 - J3 pin 16
#define BTN_DOWN   6   // GPIO6 - J3 pin 17
#define BTN_SELECT 7   // GPIO7 - J3 pin 18
```

---

## Verification

**Datasheet Pages Referenced:**
- Page 7: Pin layout diagram
- Page 8: Header J2 pin descriptions (Table 2.2.1)
- Page 9: Header J3 pin descriptions (Table 2.2.2)
- Page 10: Additional pins (Table 2.2.3)

**Syntax Check:**
```bash
python3 -m py_compile ssd1306_viewer.py
✓ Passed - No syntax errors
```

---

## ESP32 vs ESP32-S3 GPIO Differences

**GPIOs that DON'T exist on ESP32-S3:**
- GPIO 25, 27, 28, 29, 30, 31, 32 (strapping pins on original ESP32)

**GPIOs available on ESP32-S3:**
- GPIO 0-21 (with some reserved for internal use)
- GPIO 26, 33-48

**RTC-capable GPIOs (can wake from deep sleep):**
- GPIO 0-21

This is why the firmware must be updated - the old GPIO assignments are physically impossible on the V4 hardware!

---

## Testing Checklist

- [x] Python viewer syntax check
- [ ] Run viewer with QEMU device
- [ ] Verify pin labels display correctly
- [ ] Verify wire routing to buttons
- [ ] Test button clicks (GPIO 5, 6, 7)
- [ ] Update firmware with new GPIO assignments
- [ ] Test full system integration

---

**Summary:** All pin definitions have been corrected based on the official Heltec datasheet. The button GPIO assignments have been updated to use valid ESP32-S3 pins (5, 6, 7 instead of invalid 25, 26, 27). The firmware also needs these changes before it will work on real V4 hardware.
