/*
 * Pocket Ranger - Phase 0 Emulator Code
 *
 * This code runs in Wokwi emulator and will later flash to Heltec hardware
 *
 * Hardware:
 * - ESP32
 * - SSD1306 OLED Display (128x64, I2C)
 * - 3x Tactile Buttons (Up, Down, Select)
 *
 * Phase 0 Goals:
 * - Display "Hello World" on OLED
 * - Build menu navigation system
 * - Handle button inputs with debouncing
 * - Create status bar (battery, signal)
 */

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// OLED Display Settings
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
#define SCREEN_ADDRESS 0x3C

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// Button Pins (adjust for Heltec when hardware arrives)
#define BTN_UP 25
#define BTN_DOWN 26
#define BTN_SELECT 27

// Debounce settings
#define DEBOUNCE_DELAY 50
unsigned long lastDebounceTime[3] = {0, 0, 0};
int lastButtonState[3] = {HIGH, HIGH, HIGH};
int buttonState[3] = {HIGH, HIGH, HIGH};

// Menu items
const char* menuItems[] = {
  "Call Dad",
  "Call Mom",
  "I'm Okay",
  "Settings"
};
const int menuCount = 4;
int selectedItem = 0;

void setup() {
  Serial.begin(115200);
  Serial.println("Pocket Ranger - Phase 0 Starting...");

  // Initialize OLED
  if(!display.begin(SSD1306_SWITCHCAPVCC, SCREEN_ADDRESS)) {
    Serial.println(F("SSD1306 allocation failed"));
    for(;;); // Don't proceed, loop forever
  }

  // Initialize buttons
  pinMode(BTN_UP, INPUT_PULLUP);
  pinMode(BTN_DOWN, INPUT_PULLUP);
  pinMode(BTN_SELECT, INPUT_PULLUP);

  // Display startup message
  display.clearDisplay();
  display.setTextSize(2);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 20);
  display.println(F("Pocket"));
  display.println(F("Ranger"));
  display.display();
  delay(2000);

  // Show menu
  drawMenu();
}

void loop() {
  // Check buttons
  if (readButton(0, BTN_UP)) {
    // Up button pressed
    selectedItem--;
    if (selectedItem < 0) selectedItem = menuCount - 1;
    drawMenu();
  }

  if (readButton(1, BTN_DOWN)) {
    // Down button pressed
    selectedItem++;
    if (selectedItem >= menuCount) selectedItem = 0;
    drawMenu();
  }

  if (readButton(2, BTN_SELECT)) {
    // Select button pressed
    handleSelection();
  }
}

// Debounced button reading
bool readButton(int buttonIndex, int pin) {
  int reading = digitalRead(pin);

  if (reading != lastButtonState[buttonIndex]) {
    lastDebounceTime[buttonIndex] = millis();
  }

  if ((millis() - lastDebounceTime[buttonIndex]) > DEBOUNCE_DELAY) {
    if (reading != buttonState[buttonIndex]) {
      buttonState[buttonIndex] = reading;

      if (buttonState[buttonIndex] == LOW) {
        lastButtonState[buttonIndex] = reading;
        return true; // Button pressed
      }
    }
  }

  lastButtonState[buttonIndex] = reading;
  return false;
}

void drawMenu() {
  display.clearDisplay();

  // Draw status bar
  drawStatusBar();

  // Draw menu items (show 3 at a time)
  int startItem = max(0, selectedItem - 1);
  int y = 16;

  for (int i = startItem; i < min(startItem + 3, menuCount); i++) {
    if (i == selectedItem) {
      // Highlight selected item
      display.fillRect(0, y, SCREEN_WIDTH, 16, SSD1306_WHITE);
      display.setTextColor(SSD1306_BLACK);
    } else {
      display.setTextColor(SSD1306_WHITE);
    }

    display.setCursor(4, y + 4);
    display.setTextSize(1);
    display.println(menuItems[i]);

    y += 16;
  }

  display.display();
}

void drawStatusBar() {
  // Draw battery icon (simplified)
  display.drawRect(108, 2, 18, 8, SSD1306_WHITE);
  display.drawRect(126, 4, 2, 4, SSD1306_WHITE);
  display.fillRect(110, 4, 12, 4, SSD1306_WHITE); // 75% battery

  // Draw signal strength (3 bars)
  for (int i = 0; i < 3; i++) {
    display.fillRect(90 + i*4, 8 - i*2, 2, 2 + i*2, SSD1306_WHITE);
  }

  // Draw separator line
  display.drawLine(0, 12, SCREEN_WIDTH, 12, SSD1306_WHITE);
}

void handleSelection() {
  // Show confirmation
  display.clearDisplay();
  display.setTextSize(2);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(10, 20);
  display.println(F("Calling"));
  display.setCursor(10, 40);
  display.setTextSize(1);
  display.println(menuItems[selectedItem]);
  display.display();

  Serial.print("Selected: ");
  Serial.println(menuItems[selectedItem]);

  delay(2000);
  drawMenu();
}
