#!/bin/bash

# Pocket Ranger - QEMU Launcher Script
# This script runs the Pocket Ranger ESP32 firmware in QEMU with display

cd "$(dirname "$0")/build"

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║         Pocket Ranger - QEMU Emulator Launcher                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "Starting QEMU with SSD1306 OLED display emulation..."
echo ""
echo "Options:"
echo "  1) GTK display (graphical window)"
echo "  2) VNC server (connect with VNC viewer)"
echo "  3) Headless (serial output only)"
echo ""
read -p "Select option (1-3): " option

case $option in
    1)
        echo ""
        echo "Starting with GTK display..."
        echo "A window should appear showing the 128×64 OLED display."
        echo ""
        /home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
            -M esp32 \
            -drive file=flash_image.bin,if=mtd,format=raw \
            -serial mon:stdio \
            -display gtk
        ;;
    2)
        echo ""
        echo "Starting VNC server on port 5902..."
        echo "Connect with: vncviewer localhost:5902"
        echo ""
        /home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
            -M esp32 \
            -drive file=flash_image.bin,if=mtd,format=raw \
            -vnc :2 \
            2>&1 | grep -v "EM_WR\|EM_RD"
        ;;
    3)
        echo ""
        echo "Starting headless mode (serial output only)..."
        echo ""
        /home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
            -M esp32 \
            -drive file=flash_image.bin,if=mtd,format=raw \
            -serial mon:stdio \
            -nographic \
            2>&1 | grep -v "EM_WR\|EM_RD"
        ;;
    *)
        echo "Invalid option"
        exit 1
        ;;
esac
