/*
 * Status Bar Implementation
 */

#include "statusbar.h"

void statusbar_init(statusbar_t *bar, ssd1306_t *display)
{
    bar->display = display;
    bar->battery = BATTERY_FULL;
    bar->signal = SIGNAL_STRONG;
}

void statusbar_set_battery(statusbar_t *bar, battery_level_t level)
{
    bar->battery = level;
}

void statusbar_set_signal(statusbar_t *bar, signal_strength_t strength)
{
    bar->signal = strength;
}

void statusbar_draw(statusbar_t *bar)
{
    // Clear status bar area
    ssd1306_clear_area(bar->display, 0, 0, SSD1306_WIDTH, STATUSBAR_HEIGHT);

    // Draw battery icon (right side)
    // Battery body: 18x8 rectangle at x=108
    ssd1306_draw_rect(bar->display, 108, 2, 18, 8, true);
    // Battery terminal: 2x4 rectangle at x=126
    ssd1306_draw_rect(bar->display, 126, 4, 2, 4, true);

    // Fill battery based on level
    int fill_width = 0;
    if (bar->battery >= 75) {
        fill_width = 12;
    } else if (bar->battery >= 50) {
        fill_width = 8;
    } else if (bar->battery >= 25) {
        fill_width = 4;
    } else if (bar->battery > 0) {
        fill_width = 2;
    }
    if (fill_width > 0) {
        ssd1306_fill_rect(bar->display, 110, 4, fill_width, 4, true);
    }

    // Draw signal strength bars (3 bars max)
    for (int i = 0; i < bar->signal && i < 3; i++) {
        int bar_height = 2 + i * 2;
        int bar_y = 10 - bar_height;
        ssd1306_fill_rect(bar->display, 90 + i * 4, bar_y, 2, bar_height, true);
    }

    // Draw separator line
    ssd1306_draw_line(bar->display, 0, STATUSBAR_HEIGHT - 1, SSD1306_WIDTH - 1, STATUSBAR_HEIGHT - 1, true);
}
