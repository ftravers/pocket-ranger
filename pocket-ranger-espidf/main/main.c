/*
 * Pocket Ranger - Main Application
 * ESP-IDF Version for QEMU Testing
 */

#include <stdio.h>
#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/i2c.h"
#include "driver/gpio.h"
#include "esp_log.h"

#include "ssd1306.h"
#include "menu.h"
#include "statusbar.h"

static const char *TAG = "POCKET_RANGER";

// I2C Configuration (matching Arduino pins from Wokwi)
#define I2C_MASTER_SCL_IO  22    // GPIO 22 (same as Wokwi D22)
#define I2C_MASTER_SDA_IO  21    // GPIO 21 (same as Wokwi D21)
#define I2C_MASTER_NUM     I2C_NUM_0
#define I2C_MASTER_FREQ_HZ 100000

// Button Configuration - Updated for Heltec WiFi LoRa 32 V4 (ESP32-S3)
// GPIO 25 and 27 don't exist on ESP32-S3! Using GPIO 5, 6, 7 instead.
// These pins are on Header J3, pins 16-18 (all adjacent for easier wiring)
// All are RTC-capable (can wake from deep sleep) and have ADC/Touch capabilities
#define BTN_UP     5   // GPIO5 - J3 pin 16 (was GPIO25 - invalid for ESP32-S3!)
#define BTN_DOWN   6   // GPIO6 - J3 pin 17 (was GPIO26)
#define BTN_SELECT 7   // GPIO7 - J3 pin 18 (was GPIO27 - invalid for ESP32-S3!)

// Debounce settings
#define DEBOUNCE_DELAY_MS 50

// Global objects
static ssd1306_t display;
static menu_t main_menu;
static statusbar_t status_bar;

// Button state
typedef struct {
    gpio_num_t pin;
    uint32_t last_press_time;
    bool last_state;
} button_t;

static button_t buttons[] = {
    {BTN_UP, 0, true},
    {BTN_DOWN, 0, true},
    {BTN_SELECT, 0, true}
};

static esp_err_t i2c_master_init(void)
{
    i2c_config_t conf = {
        .mode = I2C_MODE_MASTER,
        .sda_io_num = I2C_MASTER_SDA_IO,
        .scl_io_num = I2C_MASTER_SCL_IO,
        .sda_pullup_en = GPIO_PULLUP_ENABLE,
        .scl_pullup_en = GPIO_PULLUP_ENABLE,
        .master.clk_speed = I2C_MASTER_FREQ_HZ,
    };

    esp_err_t err = i2c_param_config(I2C_MASTER_NUM, &conf);
    if (err != ESP_OK) {
        return err;
    }

    return i2c_driver_install(I2C_MASTER_NUM, conf.mode, 0, 0, 0);
}

static void buttons_init(void)
{
    gpio_config_t io_conf = {
        .intr_type = GPIO_INTR_DISABLE,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
    };

    io_conf.pin_bit_mask = (1ULL << BTN_UP) | (1ULL << BTN_DOWN) | (1ULL << BTN_SELECT);
    gpio_config(&io_conf);
}

static bool button_read_debounced(button_t *btn)
{
    bool current_state = gpio_get_level(btn->pin);
    uint32_t now = xTaskGetTickCount() * portTICK_PERIOD_MS;

    // Button is active low (pressed = 0)
    if (current_state == 0 && btn->last_state == 1) {
        // Button just pressed
        if (now - btn->last_press_time > DEBOUNCE_DELAY_MS) {
            btn->last_press_time = now;
            btn->last_state = current_state;
            return true;
        }
    }

    btn->last_state = current_state;
    return false;
}

static void show_splash_screen(void)
{
    ssd1306_clear(&display);

    // Draw "Pocket Ranger" splash
    ssd1306_draw_string(&display, 10, 20, "Pocket", true, 2);
    ssd1306_draw_string(&display, 10, 40, "Ranger", true, 2);

    ssd1306_refresh(&display);
    vTaskDelay(pdMS_TO_TICKS(2000));
}

static void show_selection_screen(const char *item)
{
    ssd1306_clear(&display);

    // Show "Calling..." message
    ssd1306_draw_string(&display, 10, 20, "Calling", true, 2);
    ssd1306_draw_string(&display, 10, 40, item, true, 1);

    ssd1306_refresh(&display);

    ESP_LOGI(TAG, "Selected: %s", item);

    vTaskDelay(pdMS_TO_TICKS(2000));
}

void app_main(void)
{
    ESP_LOGI(TAG, "==============================================");
    ESP_LOGI(TAG, "   Pocket Ranger - ESP-IDF Version");
    ESP_LOGI(TAG, "==============================================");

    // Initialize I2C
    ESP_ERROR_CHECK(i2c_master_init());
    ESP_LOGI(TAG, "I2C initialized on GPIO %d (SCL) and GPIO %d (SDA)",
             I2C_MASTER_SCL_IO, I2C_MASTER_SDA_IO);

    // Initialize display
    ESP_ERROR_CHECK(ssd1306_init(&display, I2C_MASTER_NUM));

    // Initialize buttons
    buttons_init();
    ESP_LOGI(TAG, "Buttons initialized on GPIO %d, %d, %d",
             BTN_UP, BTN_DOWN, BTN_SELECT);

    // Show splash screen
    show_splash_screen();

    // Initialize UI components
    statusbar_init(&status_bar, &display);
    statusbar_set_battery(&status_bar, BATTERY_75);
    statusbar_set_signal(&status_bar, SIGNAL_STRONG);

    menu_init(&main_menu, &display);
    menu_add_item(&main_menu, "Call Dad");
    menu_add_item(&main_menu, "Call Mom");
    menu_add_item(&main_menu, "I'm Okay");
    menu_add_item(&main_menu, "Settings");

    ESP_LOGI(TAG, "Menu system initialized with %d items", 4);

    // Initial draw
    ssd1306_clear(&display);
    statusbar_draw(&status_bar);
    menu_draw(&main_menu);
    ssd1306_refresh(&display);

    // Print ASCII visualization of display
    ESP_LOGI(TAG, "Display framebuffer (ASCII visualization):");
    ssd1306_print_framebuffer_ascii(&display);

    ESP_LOGI(TAG, "==============================================");
    ESP_LOGI(TAG, "  Pocket Ranger ready!");
    ESP_LOGI(TAG, "  Use buttons to navigate (simulated in QEMU)");
    ESP_LOGI(TAG, "  UP: GPIO %d | DOWN: GPIO %d | SELECT: GPIO %d",
             BTN_UP, BTN_DOWN, BTN_SELECT);
    ESP_LOGI(TAG, "==============================================");

    // Main loop
    while (1) {
        bool needs_refresh = false;

        // Check UP button
        if (button_read_debounced(&buttons[0])) {
            ESP_LOGI(TAG, "UP button pressed");
            menu_prev(&main_menu);
            needs_refresh = true;
        }

        // Check DOWN button
        if (button_read_debounced(&buttons[1])) {
            ESP_LOGI(TAG, "DOWN button pressed");
            menu_next(&main_menu);
            needs_refresh = true;
        }

        // Check SELECT button
        if (button_read_debounced(&buttons[2])) {
            ESP_LOGI(TAG, "SELECT button pressed");
            const char *selected = menu_get_selected_text(&main_menu);
            show_selection_screen(selected);

            // Redraw menu after selection
            ssd1306_clear(&display);
            statusbar_draw(&status_bar);
            menu_draw(&main_menu);
            needs_refresh = true;
        }

        // Update display if needed
        if (needs_refresh) {
            statusbar_draw(&status_bar);
            menu_draw(&main_menu);
            ssd1306_refresh(&display);
        }

        // Small delay to prevent busy-waiting
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}
