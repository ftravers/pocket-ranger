/*
 * SSD1306 OLED Display Driver for ESP-IDF
 * 128x64 monochrome display
 */

#ifndef SSD1306_H
#define SSD1306_H

#include <stdint.h>
#include <stdbool.h>
#include "driver/i2c.h"

#define SSD1306_WIDTH  128
#define SSD1306_HEIGHT 64
#define SSD1306_PAGES  8  // 64 pixels / 8 pixels per page

// SSD1306 I2C address
#define SSD1306_I2C_ADDR 0x3C

// Display handle
typedef struct {
    i2c_port_t i2c_port;
    uint8_t framebuffer[SSD1306_WIDTH * SSD1306_PAGES];
} ssd1306_t;

// Initialization
esp_err_t ssd1306_init(ssd1306_t *display, i2c_port_t i2c_port);

// Display control
esp_err_t ssd1306_refresh(ssd1306_t *display);
void ssd1306_clear(ssd1306_t *display);
void ssd1306_clear_area(ssd1306_t *display, int x, int y, int width, int height);

// Drawing primitives
void ssd1306_draw_pixel(ssd1306_t *display, int x, int y, bool on);
void ssd1306_draw_line(ssd1306_t *display, int x0, int y0, int x1, int y1, bool on);
void ssd1306_draw_rect(ssd1306_t *display, int x, int y, int width, int height, bool on);
void ssd1306_fill_rect(ssd1306_t *display, int x, int y, int width, int height, bool on);

// Text rendering (simple 6x8 font)
void ssd1306_draw_char(ssd1306_t *display, int x, int y, char c, bool on, uint8_t size);
void ssd1306_draw_string(ssd1306_t *display, int x, int y, const char *str, bool on, uint8_t size);

// Get text dimensions
int ssd1306_get_string_width(const char *str, uint8_t size);
int ssd1306_get_char_height(uint8_t size);

// Debug/visualization
void ssd1306_print_framebuffer_ascii(ssd1306_t *display);

#endif // SSD1306_H
