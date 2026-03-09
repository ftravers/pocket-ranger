#!/bin/bash
# Pocket Ranger Interactive Test Environment

echo "🚀 Launching Pocket Ranger Interactive Test"
echo "=========================================="

# Kill any existing instances
killall -9 qemu-system-xtensa python3 2>/dev/null

# Navigate to build directory
cd /home/trentoo/projects/pocket-ranger/pocket-ranger-espidf/build

# Start QEMU in background with monitor socket
echo "Starting QEMU emulator..."
/home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
    -M esp32 \
    -drive file=flash_image.bin,if=mtd,format=raw \
    -nographic \
    -monitor unix:/tmp/qemu-monitor.sock,server,nowait > /dev/null 2>&1 &

QEMU_PID=$!
echo "  QEMU started (PID: $QEMU_PID)"

# Wait for ESP32 to boot
sleep 3

# Start Python display viewer
echo "Starting display viewer..."
cd /home/trentoo/projects/pocket-ranger
DISPLAY=:0 python3 ssd1306_viewer.py &

VIEWER_PID=$!
echo "  Viewer started (PID: $VIEWER_PID)"

echo ""
echo "✅ Pocket Ranger is running!"
echo ""
echo "📺 Display Window: 'Pocket Ranger - SSD1306 Display'"
echo "🎮 Controls:"
echo "    UP Arrow    → Navigate up"
echo "    DOWN Arrow  → Navigate down"
echo "    ENTER/SPACE → Select"
echo "    ESC         → Quit viewer"
echo ""
echo "To stop everything:"
echo "    killall qemu-system-xtensa python3"
echo ""
echo "Press Ctrl+C to stop monitoring..."

# Monitor in foreground
wait $VIEWER_PID
