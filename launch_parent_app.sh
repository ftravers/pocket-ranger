#!/bin/bash

# Pocket Ranger Parent App Launcher
# This script initializes the shared state file and launches the Flutter app

echo "=== Pocket Ranger Parent App ==="
echo ""

# Initialize shared state file
STATE_FILE="/tmp/pocket_ranger_state.json"
echo "Initializing shared state file: $STATE_FILE"

cat > "$STATE_FILE" << 'EOF'
{
  "childName": "Bobo",
  "location": {
    "latitude": 37.7749,
    "longitude": -122.4194,
    "status": "At Home"
  },
  "batteryLevel": 85,
  "lastUpdate": "2026-03-09T14:30:00.000Z",
  "alerts": [],
  "geofenceActive": true,
  "connectionStatus": "connected"
}
EOF

echo "State file created successfully"
echo ""

# Launch the Flutter app
echo "Launching Flutter app..."
cd /home/trentoo/projects/pocket-ranger/parent_app
flutter run -d linux
