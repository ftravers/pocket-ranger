# Pocket Ranger Parent App

Flutter desktop application simulating the parent's mobile phone interface for monitoring and communicating with the child's Pocket Ranger device.

## Overview

This is a Flutter desktop application that will eventually become the mobile app parents use to monitor their child's location and communicate with the Pocket Ranger device. For development purposes, it runs on Linux desktop and communicates with the QEMU-emulated device via shared state files.

### Architecture

```
┌─────────────────────┐         ┌──────────────────────┐
│  Parent App         │         │  Python Viewer       │
│  (Flutter Desktop)  │◄───────►│  (Device Display)    │
└─────────────────────┘         └──────────────────────┘
         │                               │
         │                               │
         └───────────┬───────────────────┘
                     ▼
         ┌────────────────────────┐
         │  Shared State Files    │
         │  /tmp/pocket_ranger_*  │
         └────────────────────────┘
                     │
                     ▼
         ┌────────────────────────┐
         │  QEMU ESP32 Emulator   │
         │  (Device Firmware)     │
         └────────────────────────┘
```

## Getting Started

### Quick Launch

```bash
cd /home/trentoo/projects/pocket-ranger
./launch_parent_app.sh
```

## Features

- 📱 Home Screen: Child status, location, battery
- 🚨 Alerts Screen: Send quick alerts to device  
- 🗺️ Map Screen: Real-time location tracking
- ⚙️ Settings Screen: Geofence, connection management

## Development

Uses Flutter + Provider for state management. Communication via shared JSON files for QEMU development, will use Bluetooth for production.

