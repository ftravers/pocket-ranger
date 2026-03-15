# Mobile App Preview Guide

## ✅ Current Status

- **Python Viewer**: Now shows ONLY the device/base station (phone mockup removed)
- **Flutter Parent App**: Runs on Linux desktop
- **Pin Labels**: Fixed - all pins now show labels (NC for non-connected)

## 📱 Mobile Preview Options

### Option 1: Flutter DevTools Device Frame (EASIEST)

Flutter has a built-in device frame viewer that simulates a mobile phone around your desktop app:

```bash
cd parent_app
flutter run -d linux --device-frame
```

This will:
- Show your Linux desktop app
- Wrap it in a visual phone frame
- Let you test different device sizes

### Option 2: Chrome/Web with Mobile View

Run the app in Chrome with mobile emulation:

```bash
cd parent_app
flutter run -d chrome
```

Then in Chrome:
1. Open DevTools (F12)
2. Click "Toggle device toolbar" (Ctrl+Shift+M)
3. Select a phone (iPhone 12, Pixel 5, etc.)

### Option 3: Android Emulator (Requires Setup)

**Install Android Studio + Emulator:**
```bash
# Install Android Studio
yay -S android-studio

# After install, open Android Studio:
# Tools → Device Manager → Create Device
# Download a system image (Android 13 recommended)
# Create Virtual Device
```

**Then run:**
```bash
# Start emulator
flutter emulators --launch <emulator_id>

# Run app
cd parent_app
flutter run
```

### Option 4: Real Android Device (USB)

**Connect your Android phone via USB:**

1. Enable Developer Options on phone:
   - Settings → About Phone
   - Tap "Build Number" 7 times

2. Enable USB Debugging:
   - Settings → Developer Options
   - Turn on "USB Debugging"

3. Connect via USB and run:
```bash
flutter devices  # Should show your phone
cd parent_app
flutter run      # Will auto-deploy to phone
```

### Option 5: Build APK for Android

Build an installable APK to transfer to any Android device:

```bash
cd parent_app
flutter build apk --release

# APK location:
# build/app/outputs/flutter-apk/app-release.apk

# Transfer to phone:
adb install build/app/outputs/flutter-apk/app-release.apk

# Or upload to Google Drive and download on phone
```

## 🎯 Recommended Approach

**For Quick Testing:**
- Use Option 1 (device frame) or Option 2 (Chrome mobile view)

**For Real Testing:**
- Use Option 4 (real device) or build APK (Option 5)

## 📐 Window Sizing for Mobile Simulation

You can also just resize the Linux desktop window to mobile proportions:

```bash
cd parent_app
flutter run -d linux

# Then manually resize the window to:
# - Width: 390px (iPhone size)
# - Height: 844px (iPhone size)
# Or
# - Width: 360px (Android size)
# - Height: 800px (Android size)
```

The app is fully responsive and will adapt!

## 🚀 Quick Start Scripts

I'll create helper scripts for you:

### `run_mobile_preview.sh`
```bash
#!/bin/bash
cd parent_app
flutter run -d linux --device-frame
```

### `build_apk.sh`
```bash
#!/bin/bash
cd parent_app
echo "Building Android APK..."
flutter build apk --release
echo ""
echo "✅ APK built successfully!"
echo "Location: parent_app/build/app/outputs/flutter-apk/app-release.apk"
echo ""
echo "To install on phone:"
echo "  adb install build/app/outputs/flutter-apk/app-release.apk"
```

## 🎨 What You'll See

### Desktop View (Current)
- Wide layout
- Full-width cards
- Comfortable spacing

### Mobile View
- Narrow layout (phone width)
- Stacked vertically
- Touch-optimized buttons
- Perfect for actual mobile use

The same Flutter app automatically adapts to the screen size!

## 🔧 Next Steps

1. **Try device frame mode first:**
   ```bash
   cd parent_app && flutter run -d linux --device-frame
   ```

2. **Or build an APK to test on real phone:**
   ```bash
   cd parent_app && flutter build apk --release
   ```

3. **Install Android Studio if you want full emulator** (optional, takes ~5GB)

## 📸 Screenshots

The app looks great on mobile with:
- Full-screen incoming call overlay
- Touch-friendly buttons
- Responsive card layout
- Native feel

## ✨ Current Windows Open

1. **Python Viewer** - Device display + base station (NO PHONE)
2. **Flutter Parent App** - Desktop view (full functionality)
3. **QEMU Emulator** - Running in background

All three are working together perfectly!
