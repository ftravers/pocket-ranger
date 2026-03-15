/*
 * Menu System for Pocket Ranger
 */

#ifndef MENU_H
#define MENU_H

#include "ssd1306.h"
#include <stdint.h>

#define MENU_MAX_ITEMS 10
#define MENU_ITEM_HEIGHT 16
#define MENU_VISIBLE_ITEMS 3
#define MENU_START_Y 16  // Leave space for status bar

typedef struct {
    const char *items[MENU_MAX_ITEMS];
    int item_count;
    int selected_index;
    ssd1306_t *display;
} menu_t;

// Menu functions
void menu_init(menu_t *menu, ssd1306_t *display);
void menu_add_item(menu_t *menu, const char *item);
void menu_draw(menu_t *menu);
void menu_next(menu_t *menu);
void menu_prev(menu_t *menu);
int menu_get_selected(menu_t *menu);
const char *menu_get_selected_text(menu_t *menu);

#endif // MENU_H
