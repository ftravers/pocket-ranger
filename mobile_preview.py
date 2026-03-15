#!/usr/bin/env python3
"""
Mobile Phone Preview - Shows what the Ranger Relay Parent App looks like on a phone
"""
import os
import pygame
import sys

# Set SDL hints before pygame.init() for normal window behavior
os.environ['SDL_VIDEO_X11_NET_WM_BYPASS_COMPOSITOR'] = '0'
os.environ['SDL_VIDEO_WINDOW_POS'] = ''  # Let window manager position the window

pygame.init()

# Phone dimensions (typical Android phone)
PHONE_WIDTH = 400
PHONE_HEIGHT = 800
PHONE_BEZEL = 20
SCREEN_WIDTH = PHONE_WIDTH + PHONE_BEZEL * 2
SCREEN_HEIGHT = PHONE_HEIGHT + PHONE_BEZEL * 2

# Professional Color Palette
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
OFF_WHITE = (250, 250, 250)

# Primary colors - Professional blue-gray scheme
PRIMARY_DARK = (37, 50, 75)      # Deep navy blue
PRIMARY = (52, 73, 94)            # Slate blue
PRIMARY_LIGHT = (71, 95, 119)     # Light slate

# Accent colors
ACCENT = (41, 128, 185)           # Professional blue
ACCENT_LIGHT = (52, 152, 219)     # Lighter blue

# Status colors (subtle)
SUCCESS = (46, 125, 50)           # Forest green
SUCCESS_BG = (232, 245, 233)      # Very light green
WARNING = (230, 126, 34)          # Burnt orange
INFO_BG = (227, 242, 253)         # Very light blue

# Neutrals
TEXT_PRIMARY = (33, 33, 33)       # Almost black
TEXT_SECONDARY = (117, 117, 117)  # Medium gray
BORDER = (224, 224, 224)          # Light gray border
CARD_BG = (255, 255, 255)         # White cards
DIVIDER = (238, 238, 238)         # Subtle divider
DARK_GRAY = (50, 50, 50)          # Background

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Ranger Relay - Mobile Preview")

def draw_phone_frame():
    """Draw the phone bezel and screen"""
    # Phone body (black bezel)
    pygame.draw.rect(screen, BLACK, (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), border_radius=30)

    # Screen area (off-white background for professional look)
    screen_rect = pygame.Rect(PHONE_BEZEL, PHONE_BEZEL, PHONE_WIDTH, PHONE_HEIGHT)
    pygame.draw.rect(screen, OFF_WHITE, screen_rect)

    # Camera notch (top)
    notch_width = 120
    notch_height = 25
    notch_x = PHONE_BEZEL + (PHONE_WIDTH - notch_width) // 2
    pygame.draw.rect(screen, BLACK, (notch_x, PHONE_BEZEL, notch_width, notch_height), border_radius=12)

    return screen_rect

def draw_app_ui(screen_rect):
    """Draw the Ranger Relay parent app UI"""
    x = screen_rect.x
    y = screen_rect.y
    w = screen_rect.width

    # App bar - Professional dark navy
    appbar_height = 60
    pygame.draw.rect(screen, PRIMARY_DARK, (x, y, w, appbar_height))

    # Title
    title_font = pygame.font.Font(None, 32)
    title = title_font.render("Ranger Relay", True, WHITE)
    screen.blit(title, (x + 16, y + 20))

    # Connection status - subtle
    status_font = pygame.font.Font(None, 18)
    # Small dot indicator
    pygame.draw.circle(screen, SUCCESS, (x + w - 92, y + 30), 5)
    status_text = status_font.render("Connected", True, WHITE)
    screen.blit(status_text, (x + w - 82, y + 23))

    # Content area starts below app bar
    content_y = y + appbar_height + 16

    # Child Status Card
    card_height = 180
    card_padding = 16
    card_rect = pygame.Rect(x + card_padding, content_y, w - card_padding * 2, card_height)
    # Card with subtle shadow effect
    shadow_offset = 2
    pygame.draw.rect(screen, DIVIDER,
                    (card_rect.x + shadow_offset, card_rect.y + shadow_offset,
                     card_rect.width, card_rect.height), border_radius=12)
    pygame.draw.rect(screen, CARD_BG, card_rect, border_radius=12)
    pygame.draw.rect(screen, BORDER, card_rect, 1, border_radius=12)

    # Avatar - professional circle
    avatar_size = 60
    pygame.draw.circle(screen, PRIMARY_LIGHT, (card_rect.x + 30 + avatar_size//2, card_rect.y + 30), avatar_size//2)
    avatar_icon_font = pygame.font.Font(None, 36)
    avatar_icon = avatar_icon_font.render("👶", True, WHITE)
    screen.blit(avatar_icon, (card_rect.x + 30 + 10, card_rect.y + 20))

    # Child name and status
    name_font = pygame.font.Font(None, 36)
    name_text = name_font.render("Bobo", True, TEXT_PRIMARY)
    screen.blit(name_text, (card_rect.x + 110, card_rect.y + 25))

    location_font = pygame.font.Font(None, 22)
    location_text = location_font.render("At Home", True, TEXT_SECONDARY)
    screen.blit(location_text, (card_rect.x + 110, card_rect.y + 55))

    # Battery indicator - professional styling
    battery_font = pygame.font.Font(None, 22)
    battery_text = battery_font.render("85%", True, SUCCESS)
    screen.blit(battery_text, (card_rect.x + w - 100, card_rect.y + 25))
    # Battery icon (simple rectangle)
    battery_rect = pygame.Rect(card_rect.x + w - 125, card_rect.y + 28, 18, 10)
    pygame.draw.rect(screen, SUCCESS, battery_rect, 2, border_radius=2)
    pygame.draw.rect(screen, SUCCESS, (battery_rect.right, battery_rect.y + 3, 2, 4))
    fill_width = int(battery_rect.width * 0.85)
    pygame.draw.rect(screen, SUCCESS, (battery_rect.x + 1, battery_rect.y + 1, fill_width - 2, battery_rect.height - 2))

    # Time since update
    time_font = pygame.font.Font(None, 14)
    time_text = time_font.render("Updated 2m ago", True, TEXT_SECONDARY)
    screen.blit(time_text, (card_rect.x + w - 125, card_rect.y + 50))

    # Status chips - professional styling
    chip_y = card_rect.y + 100
    chip_width = (card_rect.width - 40) // 2

    # Location chip
    loc_chip = pygame.Rect(card_rect.x + 20, chip_y, chip_width, 50)
    pygame.draw.rect(screen, INFO_BG, loc_chip, border_radius=8)
    pygame.draw.rect(screen, ACCENT, loc_chip, 1, border_radius=8)
    chip_font = pygame.font.Font(None, 16)
    chip_label = chip_font.render("Location", True, TEXT_SECONDARY)
    screen.blit(chip_label, (loc_chip.x + 10, loc_chip.y + 10))
    chip_value_font = pygame.font.Font(None, 18)
    chip_value = chip_value_font.render("At Home", True, ACCENT)
    screen.blit(chip_value, (loc_chip.x + 10, loc_chip.y + 28))

    # Geofence chip
    geo_chip = pygame.Rect(card_rect.x + 30 + chip_width, chip_y, chip_width, 50)
    pygame.draw.rect(screen, SUCCESS_BG, geo_chip, border_radius=8)
    pygame.draw.rect(screen, SUCCESS, geo_chip, 1, border_radius=8)
    chip_label = chip_font.render("Geofence", True, TEXT_SECONDARY)
    screen.blit(chip_label, (geo_chip.x + 10, geo_chip.y + 10))
    chip_value = chip_value_font.render("Active", True, SUCCESS)
    screen.blit(chip_value, (geo_chip.x + 10, geo_chip.y + 28))

    # Quick Actions Card
    actions_y = content_y + card_height + 24
    actions_card = pygame.Rect(x + card_padding, actions_y, w - card_padding * 2, 220)
    # Shadow
    pygame.draw.rect(screen, DIVIDER,
                    (actions_card.x + shadow_offset, actions_card.y + shadow_offset,
                     actions_card.width, actions_card.height), border_radius=12)
    pygame.draw.rect(screen, CARD_BG, actions_card, border_radius=12)
    pygame.draw.rect(screen, BORDER, actions_card, 1, border_radius=12)

    # Quick Actions title
    actions_title_font = pygame.font.Font(None, 26)
    actions_title = actions_title_font.render("Quick Actions", True, TEXT_PRIMARY)
    screen.blit(actions_title, (actions_card.x + 20, actions_y + 20))

    # Action buttons - all use PRIMARY color for professional consistency
    btn_y = actions_y + 60
    btn_width = (actions_card.width - 60) // 2
    btn_height = 70

    # View Map button
    map_btn = pygame.Rect(actions_card.x + 20, btn_y, btn_width, btn_height)
    pygame.draw.rect(screen, PRIMARY, map_btn, border_radius=12)
    btn_font = pygame.font.Font(None, 24)
    map_icon = btn_font.render("🗺", True, WHITE)
    screen.blit(map_icon, (map_btn.centerx - 10, map_btn.centery - 18))
    map_text = pygame.font.Font(None, 18).render("View Map", True, WHITE)
    screen.blit(map_text, (map_btn.centerx - 32, map_btn.centery + 10))

    # Send Alert button
    alert_btn = pygame.Rect(actions_card.x + 30 + btn_width, btn_y, btn_width, btn_height)
    pygame.draw.rect(screen, WARNING, alert_btn, border_radius=12)
    alert_icon = btn_font.render("!", True, WHITE)
    # Draw alert icon as circle
    pygame.draw.circle(screen, WHITE, (alert_btn.centerx, alert_btn.centery - 10), 15, 3)
    screen.blit(alert_icon, (alert_btn.centerx - 5, alert_btn.centery - 22))
    alert_text = pygame.font.Font(None, 18).render("Send Alert", True, WHITE)
    screen.blit(alert_text, (alert_btn.centerx - 38, alert_btn.centery + 10))

    # Settings button
    settings_btn = pygame.Rect(actions_card.x + 20, btn_y + btn_height + 12, btn_width, btn_height)
    pygame.draw.rect(screen, PRIMARY_LIGHT, settings_btn, border_radius=12)
    settings_icon = btn_font.render("⚙", True, WHITE)
    screen.blit(settings_icon, (settings_btn.centerx - 12, settings_btn.centery - 18))
    settings_text = pygame.font.Font(None, 18).render("Settings", True, WHITE)
    screen.blit(settings_text, (settings_btn.centerx - 32, settings_btn.centery + 10))

    # Recent Alerts Card
    alerts_y = actions_y + 236
    alerts_card_height = screen_rect.bottom - alerts_y - 16
    alerts_card = pygame.Rect(x + card_padding, alerts_y, w - card_padding * 2, alerts_card_height)
    # Shadow
    pygame.draw.rect(screen, DIVIDER,
                    (alerts_card.x + shadow_offset, alerts_card.y + shadow_offset,
                     alerts_card.width, alerts_card_height), border_radius=12)
    pygame.draw.rect(screen, CARD_BG, alerts_card, border_radius=12)
    pygame.draw.rect(screen, BORDER, alerts_card, 1, border_radius=12)

    # Recent Alerts title
    alerts_title_font2 = pygame.font.Font(None, 26)
    alerts_title = alerts_title_font2.render("Recent Alerts", True, TEXT_PRIMARY)
    screen.blit(alerts_title, (alerts_card.x + 20, alerts_y + 20))

    # "No alerts" message
    no_alerts_font = pygame.font.Font(None, 20)
    no_alerts = no_alerts_font.render("No alerts sent yet", True, TEXT_SECONDARY)
    screen.blit(no_alerts, (alerts_card.centerx - 68, alerts_card.centery))

    # Store button rects for click handling
    return {'map': map_btn, 'alert': alert_btn, 'settings': settings_btn}

def main():
    clock = pygame.time.Clock()
    running = True
    buttons = None

    print("=== Ranger Relay Mobile Preview ===")
    print("Showing what the Ranger Relay parent app looks like on a mobile phone")
    print("This is the same UI you see on the desktop, just in phone dimensions")
    print("")
    print("Click the buttons to test interaction!")
    print("Press Q or ESC to quit")
    print("")

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and buttons:
                mouse_pos = event.pos
                if buttons['map'].collidepoint(mouse_pos):
                    print("✓ View Map button clicked - Would open map view")
                elif buttons['alert'].collidepoint(mouse_pos):
                    print("✓ Send Alert button clicked - Would send alert to Bobo")
                elif buttons['settings'].collidepoint(mouse_pos):
                    print("✓ Settings button clicked - Would open settings")

        # Clear screen
        screen.fill(DARK_GRAY)

        # Draw phone and UI
        screen_rect = draw_phone_frame()
        buttons = draw_app_ui(screen_rect)

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
