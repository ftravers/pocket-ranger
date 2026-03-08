# Phase 0: Emulator Code - Wokwi Sync Workflow

This directory contains the Phase 0 emulator code for Pocket Ranger.

## Workflow Options

### Option 1: Simple Browser Workflow (Easiest to Start)

1. **Open Wokwi in browser**: https://wokwi.com
2. **Start new Arduino ESP32 project**
3. **Copy code from `pocket-ranger.ino`** to Wokwi editor
4. **Load diagram**: Copy contents of `diagram.json` to diagram.json tab in Wokwi
5. **Test in browser**: Click "Start Simulation"
6. **Make changes in Wokwi**, then copy back to local files when done

**To sync back to local:**
```bash
# After editing in Wokwi browser, copy code back to:
# pocket-ranger/firmware/phase0-emulator/pocket-ranger.ino
```

### Option 2: VSCode + Wokwi Extension (Best for Development)

**Setup (one-time):**

1. **Install Wokwi extension** in VSCode:
   - Open VSCode
   - Go to Extensions (Ctrl+Shift+X)
   - Search "Wokwi"
   - Install "Wokwi Simulator"

2. **Get free license**:
   - Visit https://wokwi.com/vscode
   - Sign up for 30-day free trial (renewable)
   - Add license to VSCode

3. **Open this project in VSCode**:
   - File → Open Folder → `/home/trentoo/projects/pocket-ranger`

4. **Start simulation**:
   - Open `pocket-ranger.ino`
   - Press F1 → "Wokwi: Start Simulation"

**Workflow:**
- Edit code in VSCode (Claude can help!)
- Simulate locally with Wokwi extension
- Code stays in git repo
- No copy/paste needed!

## Files

- **pocket-ranger.ino**: Main Arduino sketch
- **diagram.json**: Wokwi hardware diagram (ESP32, OLED, buttons)
- **README.md**: This file

## Quick Start (Browser Method)

1. Go to https://wokwi.com
2. Click "New Project" → "Arduino ESP32"
3. Paste contents of `pocket-ranger.ino`
4. Replace diagram.json with contents of our `diagram.json`
5. Click "Start Simulation"
6. Use UP/DOWN buttons to navigate menu
7. Click SELECT to "call" someone

## Pin Configuration

**OLED Display (SSD1306):**
- SDA → GPIO 21
- SCL → GPIO 22
- VCC → 3.3V
- GND → GND

**Buttons:**
- UP button → GPIO 25
- DOWN button → GPIO 26
- SELECT button → GPIO 27

**Note:** These pins will need adjustment when flashing to Heltec hardware (check Heltec pinout).

## Current Features

✓ OLED "Hello World" startup screen
✓ Menu system with 4 items (Call Dad, Call Mom, I'm Okay, Settings)
✓ Up/Down navigation
✓ Select button to activate item
✓ Status bar with battery and signal icons
✓ Debounced button inputs

## Next Steps

1. Test in Wokwi emulator
2. Customize menu items
3. Add animations
4. Add multi-level menus (Settings submenu)
5. When hardware arrives, adjust pins and flash to Heltec

## Syncing with Claude Code

**When you want Claude to help edit:**

1. Make changes in Wokwi browser
2. Copy updated code to local files
3. Tell Claude what you changed
4. Claude can edit the local files
5. Copy Claude's changes back to Wokwi to test

**OR (better):**

Use VSCode + Wokwi extension so Claude can edit files directly and you simulate locally!

## Resources

- Wokwi Docs: https://docs.wokwi.com
- Wokwi VSCode Setup: https://docs.wokwi.com/vscode/getting-started
- Arduino ESP32 Reference: https://docs.espressif.com/projects/arduino-esp32
- Adafruit SSD1306 Library: https://github.com/adafruit/Adafruit_SSD1306
