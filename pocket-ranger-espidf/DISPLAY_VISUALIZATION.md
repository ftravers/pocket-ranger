# Pocket Ranger Display Visualization

## What You Would See on the 128×64 OLED Display

### Frame 1: Splash Screen (First 2 seconds)

```
┌────────────────────────────────────────────────────────────────┐
│                                                                │
│                                                                │
│                                                                │
│                                                                │
│            ██████    ███████   █████  █   █ █████ ████        │
│            █     █  █      █  █      █  █   █      █          │
│            █     █  █      █  █      ██ ██  ███    █          │
│            ██████   █      █  █      █  █   █      █          │
│            █        █      █  █      █   █  █      █          │
│            █         ███████   █████ █   █ █████  █           │
│                                                                │
│                                                                │
│            ██████     ███     █     █  █████  █████  ██████    │
│            █     █   █   █    ██    █ █       █      █     █   │
│            █     █  █     █   █ █   █ █   ██  ███    █     █   │
│            ██████   █████████  █  █  █ █    █ █      ██████    │
│            █   █   █       █   █   █ █ █    █ █      █   █     │
│            █    █  █       █   █    ██  █████  █████  █    █   │
│                                                                │
│                                                                │
│                                                                │
└────────────────────────────────────────────────────────────────┘
  0        16       32       48       64       80       96      127
```

### Frame 2: Main Menu (After splash)

```
┌────────────────────────────────────────────────────────────────┐
│ ┌──┬──┬──┬─┐   ┌┐         ╔════════════════════════════════╗  │ Row 0-11
│ │██│██│██│█│ ▓ ││         ║  S T A T U S   B A R          ║  │ (Status Bar)
│ └──┴──┴──┴─┘▓▓▓││         ╚════════════════════════════════╝  │
│   Battery   ▓▓▓││ Signal    Battery: 75%    Signal: Strong    │
│             ▓▓▓││                                              │
├────────────────────────────────────────────────────────────────┤ Row 12
│                                                                │ (Separator)
│  ┌──────────────────────────────────────────────────────────┐ │ Row 16-31
│  │████████████████████████████████████████████████████████  │ │ (Selected)
│  │██  Call Dad                                          ██  │ │ Item 1
│  │████████████████████████████████████████████████████████  │ │ (Inverted)
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│     Call Mom                                                   │ Row 32-47
│                                                                │ Item 2
│                                                                │
│                                                                │
│     I'm Okay                                                   │ Row 48-63
│                                                                │ Item 3
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

### Frame 3: Selection Screen (When SELECT pressed)

```
┌────────────────────────────────────────────────────────────────┐
│                                                                │
│                                                                │
│                                                                │
│                                                                │
│           ████  █████  █     █     █  █     █  █████          │
│          █     █    █  █     █     █  ██    █ █                │
│          █     █████   █     █     █  █ █   █ █   ██           │
│          █     █   █   █     █     █  █  █  █ █    █           │
│           ████ █    █  █████  █████   █   █ █  █████           │
│                                                                │
│                                                                │
│                                                                │
│                   Call Dad                                     │
│                                                                │
│                                                                │
│                                                                │
│                                                                │
│                                                                │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

## Display Details

### Resolution
- **Physical**: 128 × 64 pixels
- **QEMU Display**: 256 × 128 pixels (2× magnified)
- **Monochrome**: White on black background

### Layout Breakdown

**Status Bar (Top 12 pixels):**
- Battery icon (right side, 18×8 pixels)
- Signal bars (3 bars, progressive height)
- Horizontal separator line

**Menu Area (Rows 16-63):**
- 3 menu items visible at once
- Each item: 16 pixels tall
- Selected item: inverted (white background, black text)
- Font: 6×8 pixels per character

**Colors:**
- ON pixels: White (#FFFFFF)
- OFF pixels: Black (#000000)

## Current Display State

Based on the serial output, the display currently shows:

1. ✅ **Status bar** with battery at 75% and strong signal (3 bars)
2. ✅ **Menu** with "Call Dad" selected (highlighted/inverted)
3. ✅ **Visible items**: "Call Dad", "Call Mom", "I'm Okay"
4. ✅ **Hidden item**: "Settings" (scrolls into view when DOWN is pressed)

## Interaction

```
Button Actions:
- UP (GPIO 5):      Move selection up → "Settings" → "I'm Okay" → "Call Mom" → "Call Dad" → ... (J3 pin 16)
- DOWN (GPIO 6):    Move selection down → "Call Dad" → "Call Mom" → "I'm Okay" → "Settings" → ... (J3 pin 17)
- SELECT (GPIO 7):  Show "Calling [selected item]" screen for 2 seconds (J3 pin 18)

**Updated for ESP32-S3:** GPIO 25 and 27 don't exist! Now using GPIO 5, 6, 7 (all adjacent on Header J3).
```

## Technical Implementation

The display is rendered by:
1. **Framebuffer**: 1024 bytes (128 × 8 pages)
2. **Page organization**: Each byte = 8 vertical pixels
3. **I2C commands**: Sent via GPIO 21 (SDA) and 22 (SCL)
4. **Refresh**: Called after every UI update
5. **SSD1306 driver**: Handles all low-level display control

---

**Status**: ✅ Fully operational in QEMU!
**Display device**: ssd1306 @ I2C address 0x3C
**GTK window**: Would appear as "QEMU - ssd1306" if running with graphical display
