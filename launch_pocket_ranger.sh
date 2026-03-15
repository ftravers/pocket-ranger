#!/bin/bash
# Pocket Ranger Launcher
# Starts both the Python viewer and QEMU emulator together

echo "🚀 Launching Pocket Ranger System..."
echo ""

# Kill any existing instances
echo "Cleaning up existing processes..."
pkill -f ssd1306_viewer.py 2>/dev/null
pkill -f qemu-system-xtensa 2>/dev/null
sleep 1

# Start Python viewer in background
echo "Starting Python viewer..."
cd /home/trentoo/projects/pocket-ranger
python3 ./ssd1306_viewer.py &
VIEWER_PID=$!
sleep 2

# Start QEMU emulator
echo "Starting QEMU emulator..."
cd /home/trentoo/projects/pocket-ranger/pocket-ranger-espidf/build

# Run QEMU for 15 seconds to show the boot sequence and menu
timeout 15 /home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
  -M esp32 \
  -drive file=flash_image.bin,if=mtd,format=raw \
  -nographic 2>&1 | grep -v "EM_WR\|EM_RD\|BLE_CS" &

QEMU_PID=$!

echo ""
echo "✅ Pocket Ranger is running!"
echo ""
echo "📺 Python Viewer PID: $VIEWER_PID"
echo "🖥️  QEMU Emulator PID: $QEMU_PID"
echo ""
echo "Controls:"
echo "  - Click buttons in the viewer window"
echo "  - Use keyboard: ↑ ↓ ENTER"
echo "  - Press Q or ESC in viewer to quit"
echo ""
echo "Note: QEMU will timeout after 15 seconds (adjust in script if needed)"
echo ""

# Wait for viewer to exit
wait $VIEWER_PID

# Clean up QEMU when viewer exits
echo ""
echo "🛑 Shutting down..."
kill $QEMU_PID 2>/dev/null
