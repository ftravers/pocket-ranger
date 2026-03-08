#!/bin/bash
cd build
export DISPLAY=:0

echo "Starting QEMU with GTK display..."
/home/trentoo/projects/pocket-ranger/calib/build/qemu-system-xtensa \
  -M esp32 \
  -drive file=flash_image.bin,if=mtd,format=raw \
  -display gtk \
  -serial mon:stdio \
  2>&1 | grep -E "(I2C|SSD1306|Menu|Pocket Ranger|display|console)" &

QEMU_PID=$!
echo "QEMU started with PID: $QEMU_PID"
sleep 6

echo ""
echo "Checking for QEMU windows..."
wmctrl -l | grep -i qemu
echo ""

# Try to capture by searching for "SSD" in window names
echo "Searching for SSD1306 window..."
for wid in $(xdotool search --name "SSD" 2>/dev/null); do
  name=$(xdotool getwindowname $wid)
  echo "Found window $wid: '$name'"
  import -window $wid "/tmp/ssd1306_display_${wid}.png" 2>/dev/null && echo "  Saved!"
done

# Try to capture all QEMU windows
echo "Capturing all QEMU-related windows..."
for wid in $(wmctrl -l | grep -i qemu | awk '{print $1}'); do
  name=$(xdotool getwindowname $wid 2>/dev/null || echo "unknown")
  echo "Window $wid: '$name'"
  import -window $wid "/tmp/qemu_win_${wid}.png" 2>/dev/null && echo "  Captured to /tmp/qemu_win_${wid}.png"
done

ls -lh /tmp/*display*.png /tmp/qemu_win*.png 2>/dev/null || echo "No captures"

kill $QEMU_PID 2>/dev/null
wait $QEMU_PID 2>/dev/null
