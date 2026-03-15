/*
 * Status Bar for Pocket Ranger
 */

#ifndef STATUSBAR_H
#define STATUSBAR_H

#include "ssd1306.h"
#include <stdint.h>

#define STATUSBAR_HEIGHT 12

typedef enum {
    BATTERY_FULL = 100,
    BATTERY_75 = 75,
    BATTERY_50 = 50,
    BATTERY_25 = 25,
    BATTERY_LOW = 10
} battery_level_t;

typedef enum {
    SIGNAL_NONE = 0,
    SIGNAL_WEAK = 1,
    SIGNAL_MEDIUM = 2,
    SIGNAL_STRONG = 3
} signal_strength_t;

typedef struct {
    ssd1306_t *display;
    battery_level_t battery;
    signal_strength_t signal;
} statusbar_t;

// Status bar functions
void statusbar_init(statusbar_t *bar, ssd1306_t *display);
void statusbar_set_battery(statusbar_t *bar, battery_level_t level);
void statusbar_set_signal(statusbar_t *bar, signal_strength_t strength);
void statusbar_draw(statusbar_t *bar);

#endif // STATUSBAR_H
