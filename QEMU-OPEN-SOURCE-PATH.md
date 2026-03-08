# Open Source QEMU ESP32 + SSD1306 Display - Development Path

## Overview

We're taking the advanced open source path using QEMU ESP32 emulation with SSD1306 OLED display support to develop the Pocket Ranger project.

## Repository Structure

We have two related repositories:

1. **qemu_esp32** (Examples & Documentation)
   - Location: `/home/trentoo/projects/pocket-ranger/qemu_esp32`
   - GitHub: https://github.com/Ebiroll/qemu_esp32
   - Contains: ESP32 example projects, including multiple SSD1306 OLED examples

2. **calib** (Actual QEMU Source - TO BE CLONED)
   - GitHub: https://github.com/Ebiroll/calib
   - Contains: Modified QEMU with ESP32 and display emulation support
   - This is what we need to build!

## SSD1306 OLED Examples Available

In `qemu_esp32/examples/`, we have:

- `06_1306_interactive` - Interactive SSD1306 demo
- `06_duino` - SSD1306 with Arduino-style driver
- `06_oledu8g2` - Using U8G2 library (supports SSD1306 and other displays)
- `06_seedOLED` - Seed Studio OLED (SSD1106 controller)
- `06_ssd1306` - Basic SSD1306 example
- `06_ssd1306-esp-idf-i2c` - ESP-IDF I2C-based SSD1306

## Roadmap

### Phase 0: Setup & Exploration (THIS WEEKEND)

**Step 1: Clone QEMU Source**
```bash
cd /home/trentoo/projects/pocket-ranger
git clone https://github.com/Ebiroll/calib
cd calib
```

**Step 2: Install Build Dependencies (Arch Linux)**
```bash
sudo pacman -S base-devel gtk3 glib2 pixman ninja python
# For SDL (optional, but GTK is recommended for Linux):
sudo pacman -S sdl2 sdl2_image
```

**Step 3: Build QEMU with GTK Display**
```bash
mkdir build && cd build
../configure --target-list=xtensa-softmmu --enable-gtk --enable-slirp --disable-werror
make -j$(nproc)
```

Estimated time: 10-30 minutes depending on CPU

**Step 4: Get ROM File**
```bash
wget https://github.com/espressif/qemu/raw/esp-develop/pc-bios/esp32-r0-rom.bin
cp esp32-r0-rom.bin rom.bin
```

**Step 5: Test an Existing SSD1306 Example**

Let's start with `06_ssd1306-esp-idf-i2c`:

```bash
cd ../qemu_esp32/examples/06_ssd1306-esp-idf-i2c
# Build with ESP-IDF (requires ESP-IDF installed)
idf.py build
# Create flash image
gcc ../../toflash.c -o qemu_flash
./qemu_flash build/ssd1306-esp-idf-i2c.bin
# Run in QEMU
../../calib/build/qemu-system-xtensa -M esp32 \
    -drive file=esp32flash.bin,if=mtd,format=raw \
    -serial stdio \
    -display gtk
```

**Expected Result:** GTK window opens showing the SSD1306 OLED display with output!

### Phase 1: Explore Display Implementation (NEXT WEEKEND)

**Step 1: Find Display Code in QEMU**
```bash
cd /home/trentoo/projects/pocket-ranger/calib
find . -name "*ssd1306*" -o -name "*display*" | grep -v ".git"
```

Expected locations:
- `hw/display/ssd1306.c` - Main SSD1306 emulation
- `hw/i2c/i2c_esp32.c` - I2C bus implementation
- GTK display backend code

**Step 2: Read & Document SSD1306 Implementation**
- Which commands are implemented?
- Which are missing?
- How does it render to GTK?
- Can we improve it?

**Step 3: Document Findings**
Create detailed notes on:
- Supported I2C commands
- Display update mechanism
- Rendering approach
- Missing features

### Phase 2: Port Pocket Ranger Code (WEEK 3)

**Step 1: Convert Arduino Code to ESP-IDF**

Our current code in `firmware/phase0-emulator/pocket-ranger.ino` uses:
- Adafruit_SSD1306 library (Arduino)

We need to convert to:
- ESP-IDF I2C driver
- ESP-IDF SSD1306 library or port our own

**Step 2: Test in QEMU**

Build and run Pocket Ranger menu system in QEMU emulator

**Step 3: Compare with Wokwi**

Test same code in both emulators to verify compatibility

### Phase 3: Add Button GPIO Emulation (WEEK 4)

**Goal:** Add GPIO input emulation for our 3 buttons

**Tasks:**
- Study existing GPIO emulation in QEMU
- Add keyboard mapping to GPIO pins
- Test button press detection
- Map keys:
  - Arrow Up → GPIO 25
  - Arrow Down → GPIO 26
  - Enter → GPIO 27

### Phase 4: Improve & Contribute (ONGOING)

**Potential Contributions:**

1. **Complete SSD1306 Command Set**
   - Identify missing commands
   - Implement them
   - Test with various libraries

2. **Improve Display Rendering**
   - Better anti-aliasing?
   - Accurate pixel rendering
   - Performance optimization

3. **Add More Displays**
   - SSD1331 (color OLED)
   - ST7789 (already has some support)
   - ILI9341 (TFT displays)

4. **Documentation**
   - Improve setup guides
   - Add examples
   - Create tutorials

5. **GPIO Input Enhancements**
   - Keyboard to GPIO mapping UI
   - Virtual button panel
   - Touch input simulation

## Prerequisites

### Required Software

- **ESP-IDF**: For building ESP32 firmware
  - Install: https://docs.espressif.com/projects/esp-idf/en/latest/esp32/get-started/
  - Version: 4.4 or later recommended

- **Build Tools**:
  - GCC, Make, CMake
  - Git
  - Python 3

- **QEMU Dependencies**:
  - GTK3 development files
  - GLib development files
  - Pixman
  - Ninja (optional, speeds up build)

### On Arch Linux:

```bash
# QEMU build deps
sudo pacman -S base-devel gtk3 glib2 pixman ninja python

# ESP-IDF deps (if not already installed)
sudo pacman -S git wget flex bison gperf cmake python-pip python-setuptools
```

## Learning Resources

### QEMU Device Emulation
- QEMU Documentation: https://www.qemu.org/docs/master/devel/
- Device Model: https://www.qemu.org/docs/master/devel/qom.html
- I2C Devices: Look at existing devices in `hw/i2c/`

### ESP32 & QEMU
- Espressif QEMU Docs: https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-guides/tools/qemu.html
- ESP32 Technical Reference: https://www.espressif.com/sites/default/files/documentation/esp32_technical_reference_manual_en.pdf

### SSD1306 OLED
- Datasheet: https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf
- Driver Guide: Study existing implementations in examples

## Success Metrics

### Short-term (2-4 weeks)
- ✅ QEMU built successfully
- ✅ SSD1306 example running
- ✅ Display visible in GTK window
- ✅ Pocket Ranger menu ported to ESP-IDF
- ✅ Menu system running in QEMU

### Medium-term (1-2 months)
- ✅ Button GPIO emulation working
- ✅ Full Pocket Ranger UI functional in QEMU
- ✅ Identified gaps in SSD1306 implementation
- ✅ First contribution to qemu_esp32

### Long-term (3-6 months)
- ✅ Improved SSD1306 emulation contributed upstream
- ✅ GPIO input system enhanced
- ✅ Documentation improvements merged
- ✅ Pocket Ranger fully working in open source toolchain

## Current Status

- [X] Cloned qemu_esp32 examples repository
- [ ] Cloned calib (QEMU source)
- [ ] Installed build dependencies
- [ ] Built QEMU
- [ ] Tested SSD1306 example
- [ ] Explored display implementation
- [ ] Ported Pocket Ranger to ESP-IDF
- [ ] Contributed improvements

## Notes

This is the advanced, open-source path. It requires:
- Strong C programming skills (for QEMU device emulation)
- ESP-IDF knowledge (for firmware)
- Patience (QEMU is complex)
- Willingness to learn and contribute

**Benefits:**
- Fully open source development workflow
- Learn QEMU internals
- Contribute to community
- Better understanding of ESP32 hardware
- Portable, reproducible builds

**Timeline:**
- Initial setup: 1 weekend
- Getting proficient: 2-4 weeks
- Contributing improvements: Ongoing

Let's do this! 🚀
