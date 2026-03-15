/*
 * SSD1306 OLED Display Driver Implementation
 */

#include "ssd1306.h"
#include <string.h>
#include <stdlib.h>
#include "esp_log.h"

static const char *TAG = "SSD1306";

// Simple 6x8 font (ASCII 32-127)
static const uint8_t font_6x8[][6] = {
    {0x00, 0x00, 0x00, 0x00, 0x00, 0x00}, // ' '
    {0x00, 0x00, 0x5F, 0x00, 0x00, 0x00}, // '!'
    {0x00, 0x07, 0x00, 0x07, 0x00, 0x00}, // '"'
    {0x14, 0x7F, 0x14, 0x7F, 0x14, 0x00}, // '#'
    {0x24, 0x2A, 0x7F, 0x2A, 0x12, 0x00}, // '$'
    {0x23, 0x13, 0x08, 0x64, 0x62, 0x00}, // '%'
    {0x36, 0x49, 0x56, 0x20, 0x50, 0x00}, // '&'
    {0x00, 0x08, 0x07, 0x03, 0x00, 0x00}, // '''
    {0x00, 0x1C, 0x22, 0x41, 0x00, 0x00}, // '('
    {0x00, 0x41, 0x22, 0x1C, 0x00, 0x00}, // ')'
    {0x2A, 0x1C, 0x7F, 0x1C, 0x2A, 0x00}, // '*'
    {0x08, 0x08, 0x3E, 0x08, 0x08, 0x00}, // '+'
    {0x00, 0x80, 0x70, 0x30, 0x00, 0x00}, // ','
    {0x08, 0x08, 0x08, 0x08, 0x08, 0x00}, // '-'
    {0x00, 0x00, 0x60, 0x60, 0x00, 0x00}, // '.'
    {0x20, 0x10, 0x08, 0x04, 0x02, 0x00}, // '/'
    {0x3E, 0x51, 0x49, 0x45, 0x3E, 0x00}, // '0'
    {0x00, 0x42, 0x7F, 0x40, 0x00, 0x00}, // '1'
    {0x72, 0x49, 0x49, 0x49, 0x46, 0x00}, // '2'
    {0x21, 0x41, 0x49, 0x4D, 0x33, 0x00}, // '3'
    {0x18, 0x14, 0x12, 0x7F, 0x10, 0x00}, // '4'
    {0x27, 0x45, 0x45, 0x45, 0x39, 0x00}, // '5'
    {0x3C, 0x4A, 0x49, 0x49, 0x31, 0x00}, // '6'
    {0x41, 0x21, 0x11, 0x09, 0x07, 0x00}, // '7'
    {0x36, 0x49, 0x49, 0x49, 0x36, 0x00}, // '8'
    {0x46, 0x49, 0x49, 0x29, 0x1E, 0x00}, // '9'
    {0x00, 0x00, 0x14, 0x00, 0x00, 0x00}, // ':'
    {0x00, 0x40, 0x34, 0x00, 0x00, 0x00}, // ';'
    {0x00, 0x08, 0x14, 0x22, 0x41, 0x00}, // '<'
    {0x14, 0x14, 0x14, 0x14, 0x14, 0x00}, // '='
    {0x00, 0x41, 0x22, 0x14, 0x08, 0x00}, // '>'
    {0x02, 0x01, 0x59, 0x09, 0x06, 0x00}, // '?'
    {0x3E, 0x41, 0x5D, 0x59, 0x4E, 0x00}, // '@'
    {0x7C, 0x12, 0x11, 0x12, 0x7C, 0x00}, // 'A'
    {0x7F, 0x49, 0x49, 0x49, 0x36, 0x00}, // 'B'
    {0x3E, 0x41, 0x41, 0x41, 0x22, 0x00}, // 'C'
    {0x7F, 0x41, 0x41, 0x41, 0x3E, 0x00}, // 'D'
    {0x7F, 0x49, 0x49, 0x49, 0x41, 0x00}, // 'E'
    {0x7F, 0x09, 0x09, 0x09, 0x01, 0x00}, // 'F'
    {0x3E, 0x41, 0x41, 0x51, 0x73, 0x00}, // 'G'
    {0x7F, 0x08, 0x08, 0x08, 0x7F, 0x00}, // 'H'
    {0x00, 0x41, 0x7F, 0x41, 0x00, 0x00}, // 'I'
    {0x20, 0x40, 0x41, 0x3F, 0x01, 0x00}, // 'J'
    {0x7F, 0x08, 0x14, 0x22, 0x41, 0x00}, // 'K'
    {0x7F, 0x40, 0x40, 0x40, 0x40, 0x00}, // 'L'
    {0x7F, 0x02, 0x1C, 0x02, 0x7F, 0x00}, // 'M'
    {0x7F, 0x04, 0x08, 0x10, 0x7F, 0x00}, // 'N'
    {0x3E, 0x41, 0x41, 0x41, 0x3E, 0x00}, // 'O'
    {0x7F, 0x09, 0x09, 0x09, 0x06, 0x00}, // 'P'
    {0x3E, 0x41, 0x51, 0x21, 0x5E, 0x00}, // 'Q'
    {0x7F, 0x09, 0x19, 0x29, 0x46, 0x00}, // 'R'
    {0x26, 0x49, 0x49, 0x49, 0x32, 0x00}, // 'S'
    {0x03, 0x01, 0x7F, 0x01, 0x03, 0x00}, // 'T'
    {0x3F, 0x40, 0x40, 0x40, 0x3F, 0x00}, // 'U'
    {0x1F, 0x20, 0x40, 0x20, 0x1F, 0x00}, // 'V'
    {0x3F, 0x40, 0x38, 0x40, 0x3F, 0x00}, // 'W'
    {0x63, 0x14, 0x08, 0x14, 0x63, 0x00}, // 'X'
    {0x03, 0x04, 0x78, 0x04, 0x03, 0x00}, // 'Y'
    {0x61, 0x59, 0x49, 0x4D, 0x43, 0x00}, // 'Z'
    {0x00, 0x7F, 0x41, 0x41, 0x41, 0x00}, // '['
    {0x02, 0x04, 0x08, 0x10, 0x20, 0x00}, // '\'
    {0x00, 0x41, 0x41, 0x41, 0x7F, 0x00}, // ']'
    {0x04, 0x02, 0x01, 0x02, 0x04, 0x00}, // '^'
    {0x40, 0x40, 0x40, 0x40, 0x40, 0x00}, // '_'
    {0x00, 0x03, 0x07, 0x08, 0x00, 0x00}, // '`'
    {0x20, 0x54, 0x54, 0x78, 0x40, 0x00}, // 'a'
    {0x7F, 0x28, 0x44, 0x44, 0x38, 0x00}, // 'b'
    {0x38, 0x44, 0x44, 0x44, 0x28, 0x00}, // 'c'
    {0x38, 0x44, 0x44, 0x28, 0x7F, 0x00}, // 'd'
    {0x38, 0x54, 0x54, 0x54, 0x18, 0x00}, // 'e'
    {0x00, 0x08, 0x7E, 0x09, 0x02, 0x00}, // 'f'
    {0x18, 0xA4, 0xA4, 0x9C, 0x78, 0x00}, // 'g'
    {0x7F, 0x08, 0x04, 0x04, 0x78, 0x00}, // 'h'
    {0x00, 0x44, 0x7D, 0x40, 0x00, 0x00}, // 'i'
    {0x20, 0x40, 0x40, 0x3D, 0x00, 0x00}, // 'j'
    {0x7F, 0x10, 0x28, 0x44, 0x00, 0x00}, // 'k'
    {0x00, 0x41, 0x7F, 0x40, 0x00, 0x00}, // 'l'
    {0x7C, 0x04, 0x78, 0x04, 0x78, 0x00}, // 'm'
    {0x7C, 0x08, 0x04, 0x04, 0x78, 0x00}, // 'n'
    {0x38, 0x44, 0x44, 0x44, 0x38, 0x00}, // 'o'
    {0xFC, 0x18, 0x24, 0x24, 0x18, 0x00}, // 'p'
    {0x18, 0x24, 0x24, 0x18, 0xFC, 0x00}, // 'q'
    {0x7C, 0x08, 0x04, 0x04, 0x08, 0x00}, // 'r'
    {0x48, 0x54, 0x54, 0x54, 0x24, 0x00}, // 's'
    {0x04, 0x04, 0x3F, 0x44, 0x24, 0x00}, // 't'
    {0x3C, 0x40, 0x40, 0x20, 0x7C, 0x00}, // 'u'
    {0x1C, 0x20, 0x40, 0x20, 0x1C, 0x00}, // 'v'
    {0x3C, 0x40, 0x30, 0x40, 0x3C, 0x00}, // 'w'
    {0x44, 0x28, 0x10, 0x28, 0x44, 0x00}, // 'x'
    {0x4C, 0x90, 0x90, 0x90, 0x7C, 0x00}, // 'y'
    {0x44, 0x64, 0x54, 0x4C, 0x44, 0x00}, // 'z'
    {0x00, 0x08, 0x36, 0x41, 0x00, 0x00}, // '{'
    {0x00, 0x00, 0x77, 0x00, 0x00, 0x00}, // '|'
    {0x00, 0x41, 0x36, 0x08, 0x00, 0x00}, // '}'
    {0x02, 0x01, 0x02, 0x04, 0x02, 0x00}, // '~'
};

// SSD1306 Commands
#define SSD1306_CMD_DISPLAY_OFF          0xAE
#define SSD1306_CMD_DISPLAY_ON           0xAF
#define SSD1306_CMD_SET_CONTRAST         0x81
#define SSD1306_CMD_SET_DISPLAY_MODE_NORMAL   0xA6
#define SSD1306_CMD_SET_DISPLAY_MODE_INVERSE  0xA7
#define SSD1306_CMD_SET_MUX_RATIO        0xA8
#define SSD1306_CMD_SET_DISPLAY_OFFSET   0xD3
#define SSD1306_CMD_SET_START_LINE       0x40
#define SSD1306_CMD_SET_SEGMENT_REMAP    0xA1
#define SSD1306_CMD_SET_COM_SCAN_DIR     0xC8
#define SSD1306_CMD_SET_COM_PINS         0xDA
#define SSD1306_CMD_SET_CLOCK_DIV        0xD5
#define SSD1306_CMD_SET_PRECHARGE        0xD9
#define SSD1306_CMD_SET_VCOM_DESELECT    0xDB
#define SSD1306_CMD_SET_CHARGE_PUMP      0x8D
#define SSD1306_CMD_SET_MEMORY_MODE      0x20
#define SSD1306_CMD_SET_COLUMN_ADDR      0x21
#define SSD1306_CMD_SET_PAGE_ADDR        0x22
#define SSD1306_CMD_SET_PAGE_START       0xB0

// Control bytes
#define SSD1306_CONTROL_CMD_STREAM  0x00
#define SSD1306_CONTROL_DATA_STREAM 0x40

static esp_err_t ssd1306_write_command(ssd1306_t *display, uint8_t cmd)
{
    i2c_cmd_handle_t i2c_cmd = i2c_cmd_link_create();
    i2c_master_start(i2c_cmd);
    i2c_master_write_byte(i2c_cmd, (SSD1306_I2C_ADDR << 1) | I2C_MASTER_WRITE, true);
    i2c_master_write_byte(i2c_cmd, SSD1306_CONTROL_CMD_STREAM, true);
    i2c_master_write_byte(i2c_cmd, cmd, true);
    i2c_master_stop(i2c_cmd);

    esp_err_t ret = i2c_master_cmd_begin(display->i2c_port, i2c_cmd, pdMS_TO_TICKS(1000));
    i2c_cmd_link_delete(i2c_cmd);
    return ret;
}

static esp_err_t ssd1306_write_data(ssd1306_t *display, uint8_t *data, size_t len)
{
    i2c_cmd_handle_t i2c_cmd = i2c_cmd_link_create();
    i2c_master_start(i2c_cmd);
    i2c_master_write_byte(i2c_cmd, (SSD1306_I2C_ADDR << 1) | I2C_MASTER_WRITE, true);
    i2c_master_write_byte(i2c_cmd, SSD1306_CONTROL_DATA_STREAM, true);
    i2c_master_write(i2c_cmd, data, len, true);
    i2c_master_stop(i2c_cmd);

    esp_err_t ret = i2c_master_cmd_begin(display->i2c_port, i2c_cmd, pdMS_TO_TICKS(1000));
    i2c_cmd_link_delete(i2c_cmd);
    return ret;
}

esp_err_t ssd1306_init(ssd1306_t *display, i2c_port_t i2c_port)
{
    display->i2c_port = i2c_port;
    memset(display->framebuffer, 0, sizeof(display->framebuffer));

    ESP_LOGI(TAG, "Initializing SSD1306");

    // Display OFF
    ssd1306_write_command(display, SSD1306_CMD_DISPLAY_OFF);

    // Set display clock divide ratio
    ssd1306_write_command(display, SSD1306_CMD_SET_CLOCK_DIV);
    ssd1306_write_command(display, 0x80);

    // Set multiplex ratio
    ssd1306_write_command(display, SSD1306_CMD_SET_MUX_RATIO);
    ssd1306_write_command(display, 0x3F);

    // Set display offset
    ssd1306_write_command(display, SSD1306_CMD_SET_DISPLAY_OFFSET);
    ssd1306_write_command(display, 0x00);

    // Set start line
    ssd1306_write_command(display, SSD1306_CMD_SET_START_LINE | 0x00);

    // Charge pump setting
    ssd1306_write_command(display, SSD1306_CMD_SET_CHARGE_PUMP);
    ssd1306_write_command(display, 0x14);

    // Set memory addressing mode (horizontal)
    ssd1306_write_command(display, SSD1306_CMD_SET_MEMORY_MODE);
    ssd1306_write_command(display, 0x00);

    // Segment re-map
    ssd1306_write_command(display, SSD1306_CMD_SET_SEGMENT_REMAP);

    // COM output scan direction
    ssd1306_write_command(display, SSD1306_CMD_SET_COM_SCAN_DIR);

    // Set COM pins
    ssd1306_write_command(display, SSD1306_CMD_SET_COM_PINS);
    ssd1306_write_command(display, 0x12);

    // Set contrast
    ssd1306_write_command(display, SSD1306_CMD_SET_CONTRAST);
    ssd1306_write_command(display, 0xCF);

    // Set pre-charge period
    ssd1306_write_command(display, SSD1306_CMD_SET_PRECHARGE);
    ssd1306_write_command(display, 0xF1);

    // Set VCOMH deselect level
    ssd1306_write_command(display, SSD1306_CMD_SET_VCOM_DESELECT);
    ssd1306_write_command(display, 0x40);

    // Display ON (normal mode)
    ssd1306_write_command(display, SSD1306_CMD_SET_DISPLAY_MODE_NORMAL);

    // Display ON
    ssd1306_write_command(display, SSD1306_CMD_DISPLAY_ON);

    ESP_LOGI(TAG, "SSD1306 initialized successfully");
    return ESP_OK;
}

esp_err_t ssd1306_refresh(ssd1306_t *display)
{
    // Set column address range (0-127)
    ssd1306_write_command(display, SSD1306_CMD_SET_COLUMN_ADDR);
    ssd1306_write_command(display, 0);
    ssd1306_write_command(display, SSD1306_WIDTH - 1);

    // Set page address range (0-7)
    ssd1306_write_command(display, SSD1306_CMD_SET_PAGE_ADDR);
    ssd1306_write_command(display, 0);
    ssd1306_write_command(display, SSD1306_PAGES - 1);

    // Write framebuffer
    return ssd1306_write_data(display, display->framebuffer, sizeof(display->framebuffer));
}

void ssd1306_clear(ssd1306_t *display)
{
    memset(display->framebuffer, 0, sizeof(display->framebuffer));
}

void ssd1306_clear_area(ssd1306_t *display, int x, int y, int width, int height)
{
    ssd1306_fill_rect(display, x, y, width, height, false);
}

void ssd1306_draw_pixel(ssd1306_t *display, int x, int y, bool on)
{
    if (x < 0 || x >= SSD1306_WIDTH || y < 0 || y >= SSD1306_HEIGHT) {
        return;
    }

    int page = y / 8;
    int bit = y % 8;
    int index = x + page * SSD1306_WIDTH;

    if (on) {
        display->framebuffer[index] |= (1 << bit);
    } else {
        display->framebuffer[index] &= ~(1 << bit);
    }
}

void ssd1306_draw_line(ssd1306_t *display, int x0, int y0, int x1, int y1, bool on)
{
    int dx = abs(x1 - x0);
    int dy = abs(y1 - y0);
    int sx = x0 < x1 ? 1 : -1;
    int sy = y0 < y1 ? 1 : -1;
    int err = dx - dy;

    while (1) {
        ssd1306_draw_pixel(display, x0, y0, on);

        if (x0 == x1 && y0 == y1) break;

        int e2 = 2 * err;
        if (e2 > -dy) {
            err -= dy;
            x0 += sx;
        }
        if (e2 < dx) {
            err += dx;
            y0 += sy;
        }
    }
}

void ssd1306_draw_rect(ssd1306_t *display, int x, int y, int width, int height, bool on)
{
    ssd1306_draw_line(display, x, y, x + width - 1, y, on);
    ssd1306_draw_line(display, x + width - 1, y, x + width - 1, y + height - 1, on);
    ssd1306_draw_line(display, x + width - 1, y + height - 1, x, y + height - 1, on);
    ssd1306_draw_line(display, x, y + height - 1, x, y, on);
}

void ssd1306_fill_rect(ssd1306_t *display, int x, int y, int width, int height, bool on)
{
    for (int i = 0; i < height; i++) {
        ssd1306_draw_line(display, x, y + i, x + width - 1, y + i, on);
    }
}

void ssd1306_draw_char(ssd1306_t *display, int x, int y, char c, bool on, uint8_t size)
{
    if (c < 32 || c > 126) return;

    const uint8_t *glyph = font_6x8[c - 32];

    for (int col = 0; col < 6; col++) {
        uint8_t line = glyph[col];
        for (int row = 0; row < 8; row++) {
            if (line & 0x01) {
                if (size == 1) {
                    ssd1306_draw_pixel(display, x + col, y + row, on);
                } else {
                    ssd1306_fill_rect(display, x + col * size, y + row * size, size, size, on);
                }
            }
            line >>= 1;
        }
    }
}

void ssd1306_draw_string(ssd1306_t *display, int x, int y, const char *str, bool on, uint8_t size)
{
    int cursor_x = x;
    while (*str) {
        ssd1306_draw_char(display, cursor_x, y, *str, on, size);
        cursor_x += 6 * size;
        str++;
    }
}

int ssd1306_get_string_width(const char *str, uint8_t size)
{
    return strlen(str) * 6 * size;
}

int ssd1306_get_char_height(uint8_t size)
{
    return 8 * size;
}

void ssd1306_print_framebuffer_ascii(ssd1306_t *display)
{
    printf("\n╔");
    for (int i = 0; i < SSD1306_WIDTH; i++) printf("═");
    printf("╗\n");

    for (int y = 0; y < SSD1306_HEIGHT; y++) {
        printf("║");
        for (int x = 0; x < SSD1306_WIDTH; x++) {
            int page = y / 8;
            int bit = y % 8;
            int index = x + page * SSD1306_WIDTH;
            bool pixel_on = (display->framebuffer[index] & (1 << bit)) != 0;
            printf("%s", pixel_on ? "█" : " ");
        }
        printf("║\n");
    }

    printf("╚");
    for (int i = 0; i < SSD1306_WIDTH; i++) printf("═");
    printf("╝\n");
}
