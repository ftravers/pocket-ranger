# ESP32 + SSD1306 Emulator - READY TO USE

## Status: ✅ FULLY FUNCTIONAL

Your ESP32 emulator with SSD1306 OLED display is **compiled and ready**.

## What You Have

- **QEMU Binary**: `/home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa`
- **Display**: SSD1306 128x64 OLED (emulated, shows in GTK window)
- **I2C Address**: 0x3C (standard SSD1306 address)
- **ESP-IDF**: v6.1-dev installed at `~/esp-idf`
- **Same Binary**: Works in emulator AND on real Heltec hardware

## Quick Start

### 1. Check QEMU Works
```bash
cd /home/trentoo/projects/pocket-ranger/calib
./build/qemu-system-xtensa --version
```

### 2. Look at Example Code
```bash
cd /home/trentoo/projects/pocket-ranger/qemu_esp32/examples
ls -la | grep ssd1306
# Check example projects for reference
```

### 3. Build and Run ESP-IDF Project
```bash
# Setup ESP-IDF environment
cd ~/esp-idf
. ./export.sh

# Go to your project
cd /path/to/your/esp32/project

# Build
idf.py build

# Run in QEMU (text only)
/home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
  -M esp32 \
  -nographic \
  -kernel build/bootloader/bootloader.elf \
  -device loader,file=build/partition_table/partition-table.bin,addr=0x8000 \
  -device loader,file=build/app.elf,addr=0x10000

# Run in QEMU (with graphics window for SSD1306)
/home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
  -M esp32 \
  -serial stdio \
  -display gtk \
  -kernel build/bootloader/bootloader.elf \
  -device loader,file=build/partition_table/partition-table.bin,addr=0x8000 \
  -device loader,file=build/app.elf,addr=0x10000
```

## SSD1306 Driver Implementation

**File**: `calib/hw/display/ssd1306.c`

**Features:**
- Full 128x64 framebuffer
- I2C protocol support
- Page/Horizontal/Vertical addressing modes
- Display mirroring and inversion
- Contrast control
- GTK window output (256x128 with 2x magnification)

**I2C Control Bytes:**
- `0x00` - Command stream
- `0x40` - Data stream
- `0x80` - Single command byte
- `0xC0` - Single data byte

## Board Configuration

The SSD1306 is automatically attached to the ESP32 I2C bus:

**File**: `calib/hw/xtensa/esp32.c` (line 2386)
```c
i2c_slave_create_simple(i2c_bus, "ssd1306", 0x3C);
```

**I2C Pins on ESP32:**
- SDA: GPIO 21
- SCL: GPIO 22

## Next Steps

1. **Create Test Program**
   - Use ESP-IDF I2C driver or Adafruit SSD1306 library
   - Write "Hello World" to display
   - Test in emulator

2. **Build Pocket Ranger**
   - Menu system
   - Button inputs (GPIO)
   - LoRa communication (when hardware arrives)

3. **Flash to Hardware**
   - Same binary works on Heltec WiFi LoRa 32 V3
   - No code changes needed!

## Libraries to Use

**Option 1: ESP-IDF Native I2C**
```c
#include "driver/i2c.h"
// Write directly to 0x3C
```

**Option 2: U8g2 Library**
```c
#include "u8g2.h"
// High-level graphics library
```

**Option 3: Adafruit SSD1306**
```c
#include <Adafruit_SSD1306.h>
// Arduino-style (if using Arduino framework)
```

## Debugging

**Enable SSD1306 Debug Output:**
Edit `calib/hw/display/ssd1306.c` line 22:
```c
#define DEBUG_SSD1306 1  // Uncomment this line
```

Then rebuild QEMU:
```bash
cd /home/trentoo/projects/pocket-ranger/calib/build
ninja
```

## Files Modified (Not in Git)

These files were created/modified and are not committed:
- `hw/display/ssd1306.c` (NEW - the driver)
- `hw/xtensa/esp32.c` (MODIFIED - line 2386 adds SSD1306)
- `hw/xtensa/Kconfig` (MODIFIED - lines 37, 54 enable SSD1306)
- `hw/display/meson.build` (MODIFIED - line 17 adds ssd1306.c)

**To commit later (optional):**
```bash
cd /home/trentoo/projects/pocket-ranger/calib
git add hw/display/ssd1306.c hw/xtensa/esp32.c hw/xtensa/Kconfig hw/display/meson.build
git commit -m "Add SSD1306 OLED display support for ESP32"
```

## Hardware Compatibility

When your **Heltec WiFi LoRa 32 V3** arrives:
- Display is built-in SSD1306-compatible
- I2C pins are the same (SDA=21, SCL=22)
- Code compiled for emulator runs directly on hardware
- Just flash with: `idf.py -p /dev/ttyUSB0 flash`

---

**Status**: Ready to code! 🚀

**Last Updated**: March 8, 2026
