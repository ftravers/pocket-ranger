/*
 * Menu System Implementation
 */

#include "menu.h"
#include <string.h>

void menu_init(menu_t *menu, ssd1306_t *display)
{
    menu->display = display;
    menu->item_count = 0;
    menu->selected_index = 0;
    memset(menu->items, 0, sizeof(menu->items));
}

void menu_add_item(menu_t *menu, const char *item)
{
    if (menu->item_count < MENU_MAX_ITEMS) {
        menu->items[menu->item_count++] = item;
    }
}

void menu_draw(menu_t *menu)
{
    // Clear menu area (below status bar)
    ssd1306_clear_area(menu->display, 0, MENU_START_Y, SSD1306_WIDTH, SSD1306_HEIGHT - MENU_START_Y);

    // Calculate which items to show (show 3 items centered on selection)
    int start_item = menu->selected_index - 1;
    if (start_item < 0) start_item = 0;
    if (start_item + MENU_VISIBLE_ITEMS > menu->item_count) {
        start_item = menu->item_count - MENU_VISIBLE_ITEMS;
        if (start_item < 0) start_item = 0;
    }

    // Draw menu items
    int y = MENU_START_Y;
    for (int i = start_item; i < start_item + MENU_VISIBLE_ITEMS && i < menu->item_count; i++) {
        if (i == menu->selected_index) {
            // Highlight selected item
            ssd1306_fill_rect(menu->display, 0, y, SSD1306_WIDTH, MENU_ITEM_HEIGHT, true);
            ssd1306_draw_string(menu->display, 4, y + 4, menu->items[i], false, 1);
        } else {
            ssd1306_draw_string(menu->display, 4, y + 4, menu->items[i], true, 1);
        }
        y += MENU_ITEM_HEIGHT;
    }
}

void menu_next(menu_t *menu)
{
    menu->selected_index++;
    if (menu->selected_index >= menu->item_count) {
        menu->selected_index = 0;
    }
}

void menu_prev(menu_t *menu)
{
    menu->selected_index--;
    if (menu->selected_index < 0) {
        menu->selected_index = menu->item_count - 1;
    }
}

int menu_get_selected(menu_t *menu)
{
    return menu->selected_index;
}

const char *menu_get_selected_text(menu_t *menu)
{
    if (menu->selected_index >= 0 && menu->selected_index < menu->item_count) {
        return menu->items[menu->selected_index];
    }
    return NULL;
}
