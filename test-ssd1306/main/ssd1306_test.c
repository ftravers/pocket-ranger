/* Simple SSD1306 OLED Display Test for QEMU
 * Tests the SSD1306 driver implementation
 */

#include <stdio.h>
#include <string.h>
#include "driver/i2c.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#define SSD1306_I2C_ADDR   0x3C
#define SSD1306_WIDTH      128
#define SSD1306_HEIGHT     64

#define I2C_MASTER_SCL_IO  4    /* GPIO for I2C clock */
#define I2C_MASTER_SDA_IO  5    /* GPIO for I2C data */
#define I2C_MASTER_NUM     I2C_NUM_0
#define I2C_MASTER_FREQ_HZ 100000

static const char *TAG = "SSD1306_TEST";

/* SSD1306 Commands */
#define SSD1306_CONTROL_CMD_STREAM  0x00
#define SSD1306_CONTROL_DATA_STREAM 0x40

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

static esp_err_t ssd1306_write_command(uint8_t cmd)
{
    i2c_cmd_handle_t i2c_cmd = i2c_cmd_link_create();
    i2c_master_start(i2c_cmd);
    i2c_master_write_byte(i2c_cmd, (SSD1306_I2C_ADDR << 1) | I2C_MASTER_WRITE, true);
    i2c_master_write_byte(i2c_cmd, SSD1306_CONTROL_CMD_STREAM, true);
    i2c_master_write_byte(i2c_cmd, cmd, true);
    i2c_master_stop(i2c_cmd);

    esp_err_t ret = i2c_master_cmd_begin(I2C_MASTER_NUM, i2c_cmd, pdMS_TO_TICKS(1000));
    i2c_cmd_link_delete(i2c_cmd);
    return ret;
}

static esp_err_t ssd1306_write_data(uint8_t *data, size_t len)
{
    i2c_cmd_handle_t i2c_cmd = i2c_cmd_link_create();
    i2c_master_start(i2c_cmd);
    i2c_master_write_byte(i2c_cmd, (SSD1306_I2C_ADDR << 1) | I2C_MASTER_WRITE, true);
    i2c_master_write_byte(i2c_cmd, SSD1306_CONTROL_DATA_STREAM, true);
    i2c_master_write(i2c_cmd, data, len, true);
    i2c_master_stop(i2c_cmd);

    esp_err_t ret = i2c_master_cmd_begin(I2C_MASTER_NUM, i2c_cmd, pdMS_TO_TICKS(1000));
    i2c_cmd_link_delete(i2c_cmd);
    return ret;
}

static esp_err_t ssd1306_init(void)
{
    ESP_LOGI(TAG, "Initializing SSD1306 display");

    /* Display Off */
    ssd1306_write_command(0xAE);

    /* Set Display Clock Divide Ratio */
    ssd1306_write_command(0xD5);
    ssd1306_write_command(0x80);

    /* Set Multiplex Ratio */
    ssd1306_write_command(0xA8);
    ssd1306_write_command(0x3F);

    /* Set Display Offset */
    ssd1306_write_command(0xD3);
    ssd1306_write_command(0x00);

    /* Set Start Line */
    ssd1306_write_command(0x40);

    /* Charge Pump Setting */
    ssd1306_write_command(0x8D);
    ssd1306_write_command(0x14);

    /* Set Memory Addressing Mode */
    ssd1306_write_command(0x20);
    ssd1306_write_command(0x00);  /* Horizontal addressing mode */

    /* Segment Re-map */
    ssd1306_write_command(0xA1);

    /* COM Output Scan Direction */
    ssd1306_write_command(0xC8);

    /* Set COM Pins */
    ssd1306_write_command(0xDA);
    ssd1306_write_command(0x12);

    /* Set Contrast */
    ssd1306_write_command(0x81);
    ssd1306_write_command(0xCF);

    /* Set Pre-charge Period */
    ssd1306_write_command(0xD9);
    ssd1306_write_command(0xF1);

    /* Set VCOMH Deselect Level */
    ssd1306_write_command(0xDB);
    ssd1306_write_command(0x40);

    /* Entire Display ON (resume) */
    ssd1306_write_command(0xA4);

    /* Normal Display */
    ssd1306_write_command(0xA6);

    /* Display ON */
    ssd1306_write_command(0xAF);

    ESP_LOGI(TAG, "SSD1306 initialized successfully");
    return ESP_OK;
}

static void ssd1306_clear_screen(void)
{
    uint8_t zero_data[128];
    memset(zero_data, 0x00, sizeof(zero_data));

    for (int page = 0; page < 8; page++) {
        ssd1306_write_command(0xB0 + page);  /* Set page */
        ssd1306_write_command(0x00);         /* Set lower column address */
        ssd1306_write_command(0x10);         /* Set higher column address */
        ssd1306_write_data(zero_data, sizeof(zero_data));
    }
}

static void ssd1306_draw_test_pattern(void)
{
    ESP_LOGI(TAG, "Drawing test pattern");

    uint8_t pattern[128];

    /* Draw different patterns on each page */
    for (int page = 0; page < 8; page++) {
        ssd1306_write_command(0xB0 + page);
        ssd1306_write_command(0x00);
        ssd1306_write_command(0x10);

        for (int i = 0; i < 128; i++) {
            if (page == 0) {
                pattern[i] = 0xFF;  /* Top row: all pixels on */
            } else if (page == 7) {
                pattern[i] = 0xFF;  /* Bottom row: all pixels on */
            } else if (page == 3 || page == 4) {
                pattern[i] = (i % 2) ? 0xAA : 0x55;  /* Middle: checkerboard */
            } else {
                pattern[i] = 0x00;  /* Other rows: off */
            }
        }

        ssd1306_write_data(pattern, sizeof(pattern));
    }

    ESP_LOGI(TAG, "Test pattern drawn");
}

void app_main(void)
{
    ESP_LOGI(TAG, "SSD1306 QEMU Test Starting");

    /* Initialize I2C */
    ESP_ERROR_CHECK(i2c_master_init());
    ESP_LOGI(TAG, "I2C initialized");

    /* Initialize display */
    ESP_ERROR_CHECK(ssd1306_init());

    /* Clear screen */
    ssd1306_clear_screen();
    ESP_LOGI(TAG, "Screen cleared");

    /* Wait a bit */
    vTaskDelay(pdMS_TO_TICKS(1000));

    /* Draw test pattern */
    ssd1306_draw_test_pattern();

    ESP_LOGI(TAG, "Test complete - display should show pattern");
    ESP_LOGI(TAG, "Top and bottom borders, checkerboard in middle");

    /* Keep running */
    while (1) {
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
