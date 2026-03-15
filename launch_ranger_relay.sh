#!/bin/bash
# Ranger Relay Launcher
# Starts the Ranger Relay QEMU emulator with separate framebuffer

echo "🚀 Launching Ranger Relay (Parent's Transceiver)..."
echo ""

# Set environment variable for different framebuffer path
export SSD1306_FB_PATH="/tmp/ranger_relay_fb"

# Navigate to build directory
cd /home/trentoo/projects/pocket-ranger/ranger-relay-espidf/build

# Run QEMU for Ranger Relay
echo "Starting QEMU for Ranger Relay..."
echo "Framebuffer: $SSD1306_FB_PATH"
echo ""

# Run QEMU for 15 seconds
timeout 15 /home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
  -M esp32 \
  -drive file=flash_image.bin,if=mtd,format=raw \
  -nographic 2>&1 | grep -v "EM_WR\|EM_RD\|BLE_CS"

echo ""
echo "✅ Ranger Relay session ended"
