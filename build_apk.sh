#!/bin/bash

echo "📱 Building Pocket Ranger Parent App for Android..."
echo ""

cd /home/trentoo/projects/pocket-ranger/parent_app

echo "🔨 Building release APK..."
flutter build apk --release

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ APK built successfully!"
    echo ""
    echo "📦 Location:"
    echo "   parent_app/build/app/outputs/flutter-apk/app-release.apk"
    echo ""
    echo "📲 To install on Android device:"
    echo "   adb install build/app/outputs/flutter-apk/app-release.apk"
    echo ""
    echo "Or transfer the APK file to your phone and install manually."
else
    echo ""
    echo "❌ Build failed. Check errors above."
fi
