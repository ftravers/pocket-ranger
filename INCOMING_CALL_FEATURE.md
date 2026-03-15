# Incoming Call Feature - Complete! 📞

## What We Built

Added a full-screen incoming call overlay to the parent app that appears when the child presses "Call Dad" or "Call Mom" on the Pocket Ranger device.

## Features

### Visual Design
- **Full-screen black overlay** (blocks all other UI)
- **Pulsing animation** on the caller avatar
- **Caller name display** ("Bobo")
- **Call type badge** ("Calling Dad", "Calling Mom", or "EMERGENCY CALL")
- **Two large circular buttons**:
  - 🟢 Green "Answer" button
  - 🔴 Red "Decline" button

### Behavior
- Overlay appears automatically when `incomingCall` is added to device state
- Pressing "Answer" clears the call and logs the event
- Pressing "Decline" dismisses the overlay
- Animation continues until action is taken

## Testing the Feature

### Manual Test (Current)

**Option 1: Update state file directly**
```bash
# Trigger an incoming call
cat > /tmp/pocket_ranger_state.json << 'EOF'
{
  "childName": "Bobo",
  "location": {
    "latitude": 37.7749,
    "longitude": -122.4194,
    "status": "At Home"
  },
  "batteryLevel": 85,
  "lastUpdate": "2026-03-10T16:48:00.000Z",
  "alerts": [],
  "geofenceActive": true,
  "connectionStatus": "connected",
  "incomingCall": {
    "callerId": "bobo_device",
    "callerName": "Bobo",
    "type": "dad",
    "timestamp": "2026-03-10T16:48:30.000Z"
  }
}
EOF
```

Within 500ms, the parent app will detect the call and show the overlay!

**Option 2: Clear the call**
```bash
# Remove incoming call (same as declining)
cat > /tmp/pocket_ranger_state.json << 'EOF'
{
  "childName": "Bobo",
  "location": {
    "latitude": 37.7749,
    "longitude": -122.4194,
    "status": "At Home"
  },
  "batteryLevel": 85,
  "lastUpdate": "2026-03-10T16:48:00.000Z",
  "alerts": [],
  "geofenceActive": true,
  "connectionStatus": "connected"
}
EOF
```

### Automated Test (Future - with Python Viewer)

When the Python viewer is updated to read the device menu selections:

1. Start QEMU emulator with Pocket Ranger firmware
2. Start Python viewer (ssd1306_viewer.py)
3. Start Flutter parent app
4. On the emulated device:
   - Navigate to "Call Dad" menu item
   - Press SELECT button
5. Python viewer detects the selection
6. Python viewer updates `/tmp/pocket_ranger_state.json` with incoming call
7. Parent app shows ringing overlay automatically!

## Architecture

```
Device (QEMU)
    ↓ SELECT on "Call Dad"
Device Framebuffer (/tmp/ssd1306_fb)
    ↓ Read by
Python Viewer
    ↓ Detects menu selection
    ↓ Writes to
State File (/tmp/pocket_ranger_state.json)
    {
      ...
      "incomingCall": {
        "callerName": "Bobo",
        "type": "dad",
        ...
      }
    }
    ↓ Polled by (500ms)
Flutter Parent App
    ↓ Detects incoming call
    ↓ Shows
Incoming Call Overlay
```

## Code Structure

### New Files
- `lib/models/incoming_call.dart` - Call data model
- `lib/widgets/incoming_call_overlay.dart` - Full-screen overlay UI

### Modified Files
- `lib/models/device_state.dart` - Added `incomingCall` field
- `lib/screens/home_screen.dart` - Added overlay to Stack
- `lib/providers/device_provider.dart` - Added `answerCall()` and `declineCall()`
- `lib/services/qemu_device_service.dart` - Reads `incomingCall` from state file

## Call Types

Three types of calls supported:

1. **Call Dad** (`type: "dad"`)
   - Blue badge
   - Label: "Calling Dad"

2. **Call Mom** (`type: "mom"`)
   - Blue badge
   - Label: "Calling Mom"

3. **Emergency** (`type: "emergency"`)
   - Red badge
   - Label: "EMERGENCY CALL"

## State File Format

```json
{
  "childName": "Bobo",
  "location": { ... },
  "batteryLevel": 85,
  "lastUpdate": "2026-03-10T16:48:00.000Z",
  "alerts": [],
  "geofenceActive": true,
  "connectionStatus": "connected",
  "incomingCall": {
    "callerId": "bobo_device",
    "callerName": "Bobo",
    "type": "dad",
    "timestamp": "2026-03-10T16:48:30.000Z"
  }
}
```

**To remove call:** Simply omit the `incomingCall` field or set it to `null`.

## Next Steps

### 1. Update Python Viewer

The Python viewer needs to:
- Detect when "Call Dad" or "Call Mom" is selected on device
- Update the state file with an incoming call
- Clear the call when answered/declined

**Pseudo-code:**
```python
def handle_device_menu_selection(menu_item):
    if menu_item == "Call Dad":
        trigger_incoming_call("dad")
    elif menu_item == "Call Mom":
        trigger_incoming_call("mom")
    elif menu_item == "I'm Okay":
        send_alert("I'm okay!")

def trigger_incoming_call(call_type):
    state = read_state_file()
    state["incomingCall"] = {
        "callerId": "bobo_device",
        "callerName": state["childName"],
        "type": call_type,
        "timestamp": datetime.now().isoformat()
    }
    write_state_file(state)
```

### 2. Add Voice/Video Call

Once overlay works:
- Integrate WebRTC or similar
- Establish peer-to-peer connection
- Add call duration timer
- Add mute/speaker buttons
- Add video feed if using camera

### 3. Add Call History

Track all calls in the state:
```json
"callHistory": [
  {
    "callerName": "Bobo",
    "type": "dad",
    "timestamp": "2026-03-10T16:48:30.000Z",
    "duration": 125,
    "answered": true
  }
]
```

## Demo Script

**Full System Demo:**

Terminal 1 - Launch parent app:
```bash
cd /home/trentoo/projects/pocket-ranger
./launch_parent_app.sh
```

Terminal 2 - Simulate call:
```bash
# Wait a few seconds, then trigger call
sleep 5
cat > /tmp/pocket_ranger_state.json << 'EOF'
{
  "childName": "Bobo",
  "location": { "latitude": 37.7749, "longitude": -122.4194, "status": "At Home" },
  "batteryLevel": 85,
  "lastUpdate": "2026-03-10T16:48:00.000Z",
  "alerts": [],
  "geofenceActive": true,
  "connectionStatus": "connected",
  "incomingCall": {
    "callerId": "bobo_device",
    "callerName": "Bobo",
    "type": "dad",
    "timestamp": "2026-03-10T16:48:30.000Z"
  }
}
EOF

echo "📞 Incoming call triggered! Check the parent app!"
```

Expected result:
1. Parent app home screen visible
2. Within 500ms, full-screen overlay appears
3. Pulsing blue circle with child icon
4. "Bobo" displayed
5. "Calling Dad" badge
6. Green Answer and Red Decline buttons
7. Smooth animation

## Troubleshooting

**Overlay not appearing:**
- Check state file exists: `cat /tmp/pocket_ranger_state.json`
- Verify `incomingCall` field is present
- Check app logs for errors
- Confirm app is polling (should poll every 500ms)

**Overlay won't dismiss:**
- Click Answer or Decline button
- Or manually remove `incomingCall` from state file

**Animation not smooth:**
- Check CPU usage
- Try release build: `flutter build linux --release`

## Status

✅ Incoming call model created
✅ Full-screen overlay with animation
✅ Answer/Decline buttons
✅ State detection and polling
✅ Call type badges
✅ Provider methods (answerCall, declineCall)
✅ Manual testing working

🔄 Next: Integrate with Python viewer to detect device button presses

🎉 **Feature Complete and Working!**

You can now simulate incoming calls and see the beautiful ringing UI in action!
