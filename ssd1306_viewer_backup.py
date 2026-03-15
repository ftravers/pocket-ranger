#!/usr/bin/env python3
"""
Pocket Ranger SSD1306 Display Viewer
Interactive viewer with clickable buttons
"""
import os
import pygame
import sys
import time
import logging
import socket
from datetime import datetime

# Set SDL hints before pygame.init() to ensure proper window behavior
os.environ['SDL_VIDEO_X11_NET_WM_BYPASS_COMPOSITOR'] = '0'
os.environ['SDL_VIDEO_WINDOW_POS'] = ''  # Let WM decide position

# Setup logging
LOG_FILE = '/tmp/ssd1306_viewer.log'
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, mode='w'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Display dimensions
OLED_WIDTH = 128
OLED_HEIGHT = 64
OLED_SCALE = 3  # Scale up the OLED display (reduced from 6 to 3)

# Window dimensions - optimized for single unit display
WINDOW_WIDTH = 1000  # Appropriate width for single display with wiring
WINDOW_HEIGHT = 850  # Compact height for device display only (no phone mockup)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)
BUTTON_COLOR = (80, 80, 120)
BUTTON_HOVER = (100, 100, 150)
BUTTON_PRESSED = (60, 60, 100)

# GPIO button pins
BTN_UP = 25
BTN_DOWN = 26
BTN_SELECT = 27

class Button:
    def __init__(self, x, y, width, height, text, gpio_pin):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.gpio_pin = gpio_pin
        self.is_hovered = False
        self.is_pressed = False

    def draw(self, screen, font):
        color = BUTTON_PRESSED if self.is_pressed else (BUTTON_HOVER if self.is_hovered else BUTTON_COLOR)
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 3, border_radius=10)

        text_surf = font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered

    def check_click(self, pos):
        if self.rect.collidepoint(pos):
            return True
        return False

def init_display():
    pygame.init()
    # Use RESIZABLE for tiling WM compatibility, but we'll maintain aspect ratio in drawing
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Pocket Ranger - Interactive Display")

    # Set window size hints for X11 (prevents excessive resizing)
    try:
        from pygame import display
        import os
        if os.environ.get('DISPLAY'):
            # Suggest preferred size to window manager
            display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
    except:
        pass

    return screen

def read_framebuffer(path="/tmp/ssd1306_fb"):
    """Read 1024-byte framebuffer (128x64 / 8 pages)"""
    try:
        if not os.path.exists(path):
            logger.warning(f"Framebuffer file does not exist: {path}")
            return None

        with open(path, "rb") as f:
            data = f.read(1024)
            if len(data) == 1024:
                # Log first time we successfully read data
                if not hasattr(read_framebuffer, 'first_read'):
                    logger.info(f"Successfully read framebuffer: {len(data)} bytes")
                    logger.debug(f"First 32 bytes (hex): {data[:32].hex()}")
                    read_framebuffer.first_read = True
                return data
            else:
                logger.warning(f"Framebuffer size incorrect: {len(data)} bytes (expected 1024)")
                return None
    except Exception as e:
        logger.error(f"Error reading framebuffer: {e}")
    return None

def draw_oled_display(screen, fb_data, x_offset, y_offset):
    """Draw the OLED display scaled up"""
    if not fb_data:
        return

    # Draw bezel/frame around display
    bezel_rect = pygame.Rect(x_offset - 20, y_offset - 20,
                             OLED_WIDTH * OLED_SCALE + 40,
                             OLED_HEIGHT * OLED_SCALE + 40)
    pygame.draw.rect(screen, DARK_GRAY, bezel_rect, border_radius=15)

    # Draw display background
    display_rect = pygame.Rect(x_offset, y_offset,
                               OLED_WIDTH * OLED_SCALE,
                               OLED_HEIGHT * OLED_SCALE)
    pygame.draw.rect(screen, BLACK, display_rect)

    # Draw pixels
    for page in range(8):  # 8 pages
        for col in range(128):  # 128 columns
            byte = fb_data[col + page * 128]
            for bit in range(8):
                if byte & (1 << bit):
                    y = page * 8 + bit
                    pixel_rect = pygame.Rect(
                        x_offset + col * OLED_SCALE,
                        y_offset + y * OLED_SCALE,
                        OLED_SCALE,
                        OLED_SCALE
                    )
                    pygame.draw.rect(screen, WHITE, pixel_rect)

def draw_wire_jump(screen, x, y, direction='vertical', color=(100, 150, 255), jump_size=10):
    """Draw a wire jump arc to indicate non-connected crossing wires"""
    if direction == 'vertical':
        # Draw arc going right (wire going up/down jumps over horizontal wire)
        # Draw thicker arc for visibility
        for offset in range(3):
            pygame.draw.arc(screen, color,
                           pygame.Rect(x - jump_size//2 - offset, y - jump_size//2, jump_size + offset*2, jump_size),
                           -3.14159/2, 3.14159/2, 2)  # Right-facing arc
    else:  # horizontal
        # Draw arc going up (wire going left/right jumps over vertical wire)
        # Draw thicker arc for visibility
        for offset in range(3):
            pygame.draw.arc(screen, color,
                           pygame.Rect(x - jump_size//2, y - jump_size//2 - offset, jump_size, jump_size + offset*2),
                           0, 3.14159, 2)  # Top-facing arc

def draw_gpio_wiring(screen, center_x, y_offset, buttons):
    """Draw ESP32-WROOM-32 module pin diagram with dual-row layout"""
    tiny_font = pygame.font.Font(None, 14)
    small_font = pygame.font.Font(None, 16)
    title_font = pygame.font.Font(None, 24)

    # Colors
    pin_color = (255, 215, 0)  # Gold for pins
    active_pin_color = (100, 255, 100)  # Green for active GPIO
    wire_color = (100, 150, 255)  # Light blue for wires
    label_color = (200, 200, 200)  # Light gray for labels

    # Title removed - Heltec label on board is sufficient

    # Heltec WiFi Kit 32 board (horizontal orientation - pins on top and bottom)
    module_width = 600  # Wider to accommodate vertical pin labels without overlap
    module_height = 200  # Taller to accommodate vertical pin labels
    module_x = center_x - module_width // 2
    module_y = y_offset

    # Calculate wire routing zones (around the outside of the board)
    left_wire_zone = module_x - 50  # Wire routing zone on left side (wider for ground wire)
    right_wire_zone = module_x + module_width + 50  # Wire routing zone on right side (wider for signal wires)

    # Draw module body
    pygame.draw.rect(screen, (30, 30, 60), (module_x, module_y, module_width, module_height), border_radius=5)
    pygame.draw.rect(screen, WHITE, (module_x, module_y, module_width, module_height), 2, border_radius=5)

    # Draw OLED display on the board (centered both horizontally and vertically)
    oled_display_width = 40
    oled_display_height = 20
    oled_display_x = center_x - oled_display_width // 2
    # Center the OLED+label group vertically (account for label height ~16px + 15px gap)
    label_height = 16  # Approximate small font height
    gap = 15  # Gap between OLED and label
    total_height = oled_display_height + gap + label_height
    oled_display_y = module_y + (module_height - total_height) // 2
    # OLED bezel
    pygame.draw.rect(screen, (20, 20, 30), (oled_display_x - 3, oled_display_y - 3,
                                             oled_display_width + 6, oled_display_height + 6), border_radius=2)
    # OLED screen (blue-ish tint to show it's active)
    pygame.draw.rect(screen, (10, 30, 60), (oled_display_x, oled_display_y,
                                             oled_display_width, oled_display_height))
    pygame.draw.rect(screen, (100, 150, 200), (oled_display_x, oled_display_y,
                                                oled_display_width, oled_display_height), 1)
    # OLED label
    oled_label_font = pygame.font.Font(None, 12)
    oled_label = oled_label_font.render("OLED", True, (150, 150, 150))
    oled_label_rect = oled_label.get_rect(center=(oled_display_x + oled_display_width // 2,
                                                    oled_display_y + oled_display_height // 2))
    screen.blit(oled_label, oled_label_rect)

    # Draw USB-C connector on the left side
    usb_width = 12
    usb_height = 20
    usb_x = module_x - usb_width
    usb_y = module_y + (module_height - usb_height) // 2
    # USB-C body (silver)
    pygame.draw.rect(screen, (180, 180, 180), (usb_x, usb_y, usb_width, usb_height), border_radius=2)
    pygame.draw.rect(screen, (120, 120, 120), (usb_x, usb_y, usb_width, usb_height), 1, border_radius=2)
    # USB-C port opening (darker)
    pygame.draw.rect(screen, (40, 40, 40), (usb_x + 2, usb_y + 4, usb_width - 4, usb_height - 8), border_radius=1)
    # USB label
    usb_label = tiny_font.render("USB-C", True, (150, 150, 150))
    usb_label_rect = usb_label.get_rect(center=(usb_x - 20, usb_y + usb_height // 2))
    screen.blit(usb_label, usb_label_rect)

    # Draw battery connector on the right side (JST connector)
    battery_width = 18
    battery_height = 12
    battery_x = module_x + module_width
    battery_y = module_y + (module_height - battery_height) // 2
    # Battery connector (white JST style)
    pygame.draw.rect(screen, (200, 200, 200), (battery_x, battery_y, battery_width, battery_height), border_radius=2)
    pygame.draw.rect(screen, (100, 100, 100), (battery_x, battery_y, battery_width, battery_height), 1, border_radius=2)
    # Connector pins (small dark rectangles)
    pin_width = 2
    pin_spacing = 4
    for i in range(2):
        pygame.draw.rect(screen, (40, 40, 40),
                        (battery_x + 6 + i * pin_spacing, battery_y + 3, pin_width, battery_height - 6))
    # Battery label
    battery_label = tiny_font.render("BAT", True, (150, 150, 150))
    battery_label_rect = battery_label.get_rect(center=(battery_x + battery_width + 15, battery_y + battery_height // 2))
    screen.blit(battery_label, battery_label_rect)

    # Module label (below OLED, centered)
    module_label = small_font.render("Heltec WiFi LoRa 32 V4", True, WHITE)
    # Position below the OLED with some spacing
    label_y = oled_display_y + oled_display_height + 15
    module_label_rect = module_label.get_rect(center=(center_x, label_y))
    screen.blit(module_label, module_label_rect)

    # Pin 1 indicator (dot)
    pygame.draw.circle(screen, WHITE, (module_x + 15, module_y + 10), 3)

    # Header J3 (Left side) - Heltec WiFi LoRa 32 V4 - 20 pins (top to bottom)
    left_pins = [
        "GND", "", "3V3", "3V3", "", "ADC_Ctrl", "FEM_PA", "",
        "RST", "PPS", "Wakeup", "TX", "RX", "TCH1",
        "FEM_EN", "TCH3", "TCH4", "TCH8", "TCH9", "VFEM"
    ]

    # Header J2 (Right side) - Heltec WiFi LoRa 32 V4 - 20 pins (top to bottom)
    right_pins = [
        "GND", "", "5V", "5V", "Vin", "Vin", "U0RXD", "U0TXD",
        "RST", "IO0", "IO36", "IO35", "IO34", "IO33",
        "IO47", "IO48", "IO26", "IO21", "IO20", "IO19"
    ]

    pin_spacing = 26  # Horizontal spacing between pins (reduced for narrower board)
    pin_start_x = module_x + 15  # Start pins closer to edge
    pin_size = 5  # Pin circle size

    # Draw top row pins (left side pins rotated 90°)
    for i, pin_name in enumerate(left_pins):
        pin_x = pin_start_x + i * pin_spacing
        pin_y = module_y

        # Check if this is one of our active GPIO pins or GND pin
        is_active = pin_name in ["IO25", "IO26", "IO27"]  # V4: Note GPIO25/27 don't exist
        is_gnd = (pin_name == "GND" and i == 0)  # Highlight the GND pin used for return (first pin)
        color = active_pin_color if is_active else ((200, 200, 200) if is_gnd else pin_color)

        pygame.draw.circle(screen, color, (pin_x, pin_y), pin_size)

        # Pin label on board, vertical text (rotated 90°)
        if pin_name:  # Only draw label if pin name exists
            label_clr = color if (is_active or is_gnd) else label_color
            label = tiny_font.render(pin_name, True, label_clr)
            label = pygame.transform.rotate(label, 90)
            label_rect = label.get_rect(center=(pin_x, pin_y + 35))
            screen.blit(label, label_rect)

    # Draw bottom row pins (right side pins rotated 90°)
    for i, pin_name in enumerate(right_pins):
        pin_x = pin_start_x + i * pin_spacing
        pin_y = module_y + module_height

        is_active = False
        color = pin_color

        pygame.draw.circle(screen, color, (pin_x, pin_y), pin_size)

        # Pin label on board, vertical text (rotated 90°)
        if pin_name:  # Only draw label if pin name exists
            label = tiny_font.render(pin_name, True, label_color)
            label = pygame.transform.rotate(label, 90)
            label_rect = label.get_rect(center=(pin_x, pin_y - 35))
            screen.blit(label, label_rect)

    # Draw wires from active GPIO pins to actual interactive buttons (routing around outside)
    # V4 pinout: GPIO25 and GPIO27 don't exist - need to update button GPIOs
    gpio_pin_mapping = {
        25: {"pin_index": 16, "label": "IO26", "side": "top", "offset": 0},  # UP button - NOTE: GPIO25 doesn't exist on V4!
        26: {"pin_index": 16, "label": "IO26", "side": "top", "offset": 1},  # DOWN button
        27: {"pin_index": 16, "label": "IO26", "side": "top", "offset": 2},  # SELECT button - NOTE: GPIO27 doesn't exist on V4!
    }

    for button in buttons:
        if button.gpio_pin in gpio_pin_mapping:
            config = gpio_pin_mapping[button.gpio_pin]
            # Calculate pin position on horizontal layout
            pin_x = pin_start_x + config["pin_index"] * pin_spacing
            pin_y = module_y  # Top row

            # Center of the actual button
            button_center_x = button.rect.x + button.rect.width // 2
            button_top_y = button.rect.y

            # Each wire gets progressively more offset to avoid overlapping
            wire_spacing = 15  # Space between parallel wires
            horizontal_offset = config["offset"] * wire_spacing
            vertical_offset = config["offset"] * 8  # Stagger vertical drops too

            # Route wires around the OUTSIDE of the board with unique paths
            # Step 1: Go up from pin with staggered heights
            wire_drop_y = module_y - 20 - vertical_offset
            pygame.draw.line(screen, wire_color, (pin_x, pin_y), (pin_x, wire_drop_y), 2)

            # Step 2: Route to the right side wire zone with horizontal separation
            route_x = right_wire_zone + horizontal_offset
            pygame.draw.line(screen, wire_color, (pin_x, wire_drop_y), (route_x, wire_drop_y), 2)

            # Step 3: Go down past the board with staggered bottom positions
            wire_bottom_y = module_y + module_height + 35 + vertical_offset
            pygame.draw.line(screen, wire_color, (route_x, wire_drop_y), (route_x, wire_bottom_y), 2)

            # Offset signal wire connection to right side of button (avoid ground wire on left)
            signal_wire_x = button_center_x + 15  # 15px to the right of center

            # Step 4: Route horizontally to button column
            pygame.draw.line(screen, wire_color, (route_x, wire_bottom_y), (signal_wire_x, wire_bottom_y), 2)

            # Step 5: Go down to button
            pygame.draw.line(screen, wire_color, (signal_wire_x, wire_bottom_y), (signal_wire_x, button_top_y), 2)

    # Ground rail below the actual buttons
    if buttons:
        first_button = buttons[0]
        last_button = buttons[-1]
        gnd_y = first_button.rect.y + first_button.rect.height + 15
        gnd_start_x = first_button.rect.x - 20
        gnd_end_x = last_button.rect.x + last_button.rect.width + 20

        # Draw ground wires from each button to ground rail (offset from center to avoid signal wires)
        for button in buttons:
            button_center_x = button.rect.x + button.rect.width // 2
            button_bottom_y = button.rect.y + button.rect.height
            # Offset ground wire to the left of button center to avoid overlapping signal wire
            gnd_wire_x = button_center_x - 15  # 15px to the left of center
            # Ground wire from bottom of button to rail
            pygame.draw.line(screen, (150, 150, 150), (gnd_wire_x, button_bottom_y), (gnd_wire_x, gnd_y), 3)

        # Ground rail
        pygame.draw.line(screen, (150, 150, 150), (gnd_start_x, gnd_y), (gnd_end_x, gnd_y), 3)

        # Wire from ground rail back to GND pin on board (routing around left side)
        gnd_pin_index = 1  # GND is the second pin on top row
        gnd_pin_x = pin_start_x + gnd_pin_index * pin_spacing
        gnd_pin_y = module_y  # Top row

        # Draw ground return wire (gray color) routing around LEFT side of board
        gnd_wire_color = (150, 150, 150)
        rail_center_x = (gnd_start_x + gnd_end_x) // 2

        # Route ground wire around the LEFT side of the board (avoiding buttons)
        gnd_route_bottom_y = gnd_y

        # Step 1: Route LEFT first from ground rail (avoiding going up through buttons!)
        gnd_route_x = left_wire_zone - 10  # Extra offset to left
        pygame.draw.line(screen, gnd_wire_color, (rail_center_x, gnd_route_bottom_y), (gnd_route_x, gnd_route_bottom_y), 3)

        # Step 2: Now go up along the left side (clear of buttons and board)
        gnd_route_mid_y = module_y + module_height + 40  # Level with bottom of board
        pygame.draw.line(screen, gnd_wire_color, (gnd_route_x, gnd_route_bottom_y), (gnd_route_x, gnd_route_mid_y), 3)

        # Step 3: Continue up past the board (higher than signal wires)
        gnd_route_top_y = module_y - 25  # Higher up than signal wires
        pygame.draw.line(screen, gnd_wire_color, (gnd_route_x, gnd_route_mid_y), (gnd_route_x, gnd_route_top_y), 3)

        # Step 4: Route right to GND pin column
        pygame.draw.line(screen, gnd_wire_color, (gnd_route_x, gnd_route_top_y), (gnd_pin_x, gnd_route_top_y), 3)

        # Step 5: Connect down to GND pin
        pygame.draw.line(screen, gnd_wire_color, (gnd_pin_x, gnd_route_top_y), (gnd_pin_x, gnd_pin_y), 3)

        # Ground symbol at center of rail
        rail_center_x = (gnd_start_x + gnd_end_x) // 2
        for i in range(3):
            line_width = 30 - i * 8
            line_y = gnd_y + 3 + i * 3
            pygame.draw.line(screen, (150, 150, 150),
                            (rail_center_x - line_width // 2, line_y),
                            (rail_center_x + line_width // 2, line_y), 2)

        # Note
        note_font = pygame.font.Font(None, 14)
        note_y = gnd_y + 15
        note_text = note_font.render("Active LOW (internal pull-ups enabled)", True, (150, 150, 150))
        note_rect = note_text.get_rect(center=(rail_center_x, note_y))
        screen.blit(note_text, note_rect)

def send_qemu_command(command):
    """Send command to QEMU monitor socket"""
    try:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(1.0)
        sock.connect("/tmp/qemu-monitor.sock")

        # Read initial prompt
        sock.recv(4096)

        # Send command
        sock.send(f"{command}\n".encode())

        # Read response
        response = sock.recv(4096).decode()
        sock.close()

        return response
    except Exception as e:
        logger.error(f"Failed to send QEMU command: {e}")
        return None

def send_button_press(pin):
    """Send button press to QEMU via GPIO injection"""
    # Buttons are active low, so press = 0, release = 1
    logger.info(f"Button pressed: GPIO {pin}")

    # Send button press (active low)
    response_press = send_qemu_command(f"esp32_gpio_set {pin} 0")
    if response_press:
        logger.debug(f"Press response: {response_press.strip()}")

    # Brief delay for button press
    time.sleep(0.05)

    # Send button release
    response_release = send_qemu_command(f"esp32_gpio_set {pin} 1")
    if response_release:
        logger.debug(f"Release response: {response_release.strip()}")

def draw_phone_mockup(screen, x, y, width, height, phone_state, title):
    """Draw an interactive phone mockup"""
    small_font = pygame.font.Font(None, 20)
    medium_font = pygame.font.Font(None, 24)
    large_font = pygame.font.Font(None, 32)

    # Phone body (outer shell)
    phone_rect = pygame.Rect(x, y, width, height)
    pygame.draw.rect(screen, (30, 30, 30), phone_rect, border_radius=20)

    # Phone screen (inner display)
    screen_margin = 8
    screen_rect = pygame.Rect(x + screen_margin, y + screen_margin,
                              width - 2*screen_margin, height - 2*screen_margin)
    pygame.draw.rect(screen, (20, 20, 40), screen_rect, border_radius=15)

    # Status bar
    status_bar_height = 30
    status_bar_rect = pygame.Rect(screen_rect.x, screen_rect.y, screen_rect.width, status_bar_height)
    pygame.draw.rect(screen, (10, 10, 30), status_bar_rect, border_top_left_radius=15, border_top_right_radius=15)

    # Battery indicator
    battery_text = small_font.render(f"{phone_state.battery}%", True, (100, 255, 100))
    screen.blit(battery_text, (screen_rect.x + screen_rect.width - 50, screen_rect.y + 8))

    # Time
    time_text = small_font.render("12:34", True, WHITE)
    screen.blit(time_text, (screen_rect.x + 10, screen_rect.y + 8))

    # App title
    title_y = screen_rect.y + status_bar_height + 15
    title_surf = large_font.render(title, True, WHITE)
    title_rect = title_surf.get_rect(center=(screen_rect.centerx, title_y))
    screen.blit(title_surf, title_rect)

    # Content area
    content_y = title_y + 40
    content_height = screen_rect.height - status_bar_height - 80

    return screen_rect, content_y, content_height

def create_phone_buttons(phone_state, screen_rect, content_y):
    """Create clickable buttons for phone UI"""
    buttons = []
    button_width = screen_rect.width - 40
    button_height = 50
    button_x = screen_rect.x + 20
    spacing = 15

    if phone_state.current_screen == PhoneScreen.HOME:
        # Home screen buttons
        buttons.append(PhoneButton(button_x, content_y, button_width, button_height,
                                  "View Map", lambda: setattr(phone_state, 'current_screen', PhoneScreen.MAP)))
        buttons.append(PhoneButton(button_x, content_y + button_height + spacing, button_width, button_height,
                                  "Send Alert", lambda: setattr(phone_state, 'current_screen', PhoneScreen.ALERTS)))
        buttons.append(PhoneButton(button_x, content_y + 2*(button_height + spacing), button_width, button_height,
                                  "Settings", lambda: setattr(phone_state, 'current_screen', PhoneScreen.SETTINGS)))

    elif phone_state.current_screen == PhoneScreen.ALERTS:
        # Alert screen buttons
        buttons.append(PhoneButton(button_x, content_y, button_width, button_height,
                                  "Come Home", lambda: phone_state.send_alert("Time to come home!")))
        buttons.append(PhoneButton(button_x, content_y + button_height + spacing, button_width, button_height,
                                  "Check In", lambda: phone_state.send_alert("Please check in")))
        buttons.append(PhoneButton(button_x, content_y + 2*(button_height + spacing), button_width, button_height,
                                  "< Back", lambda: setattr(phone_state, 'current_screen', PhoneScreen.HOME)))

    elif phone_state.current_screen == PhoneScreen.SETTINGS:
        # Settings screen buttons
        geofence_text = "Disable Geofence" if phone_state.geofence_active else "Enable Geofence"
        buttons.append(PhoneButton(button_x, content_y, button_width, button_height,
                                  geofence_text, lambda: phone_state.update_geofence(not phone_state.geofence_active)))
        buttons.append(PhoneButton(button_x, content_y + button_height + spacing, button_width, button_height,
                                  "< Back", lambda: setattr(phone_state, 'current_screen', PhoneScreen.HOME)))

    elif phone_state.current_screen == PhoneScreen.MAP:
        # Map screen buttons
        buttons.append(PhoneButton(button_x, content_y + 200, button_width, button_height,
                                  "< Back", lambda: setattr(phone_state, 'current_screen', PhoneScreen.HOME)))

    return buttons

def main():
    logger.info("="*60)
    logger.info("Pocket Ranger Viewer Starting")
    logger.info(f"Log file: {LOG_FILE}")
    logger.info(f"Framebuffer path: /tmp/ssd1306_fb")
    logger.info("="*60)

    screen = init_display()
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)
    title_font = pygame.font.Font(None, 48)
    debug_font = pygame.font.Font(None, 20)

    # Calculate OLED display position (centered in top portion)
    oled_x = (WINDOW_WIDTH - OLED_WIDTH * OLED_SCALE) // 2
    oled_y = 70

    # Calculate vertical layout for better centering
    # Components: Title(~50px) + OLED(384px) + Gap(35px) + Wiring(160px) + Gap(30px) + Buttons(80px) + Instructions(50px) = ~789px
    # Center this in 850px window with balanced spacing

    # Wiring diagram positioned right after OLED
    wiring_gap = 80  # Increased gap between OLED and wiring
    wiring_height = 160  # Compact height for horizontal pin layout

    # Buttons positioned after wiring with larger gap for wire visibility
    button_gap = 100  # Large gap between wiring and buttons to show wires
    button_width = 150
    button_height = 80
    button_spacing = 50
    button_y = oled_y + OLED_HEIGHT * OLED_SCALE + wiring_gap + wiring_height + button_gap

    # Create buttons with placeholder x positions (will be updated each frame)
    buttons = [
        Button(0, button_y, button_width, button_height, "UP ▲", BTN_UP),
        Button(0, button_y, button_width, button_height, "DOWN ▼", BTN_DOWN),
        Button(0, button_y, button_width, button_height, "SELECT ✓", BTN_SELECT),
    ]

    # Initialize phone states
    phone_state = PhoneState()
    phone_buttons = []

    logger.info("Pocket Ranger Viewer Ready")
    logger.info("Controls:")
    logger.info("  Click buttons with mouse OR use keyboard:")
    logger.info("  UP Arrow / Click UP button    = Navigate up")
    logger.info("  DOWN Arrow / Click DOWN button = Navigate down")
    logger.info("  ENTER/SPACE / Click SELECT     = Select item")
    logger.info("  ESC or Q                       = Quit")
    logger.info("")

    # Debug info tracking
    debug_info = {
        'fb_exists': False,
        'fb_size': 0,
        'last_read_time': None,
        'read_count': 0,
        'error_count': 0,
        'fps': 0
    }

    running = True
    last_click_time = 0
    CLICK_DEBOUNCE = 0.2  # 200ms debounce
    frame_count = 0
    fps_update_time = time.time()

    while running:
        current_time = time.time()
        mouse_pos = pygame.mouse.get_pos()

        # Get actual window dimensions (may change with tiling WM)
        actual_width, actual_height = screen.get_size()

        # Update button positions to keep them centered
        total_button_width = 3 * button_width + 2 * button_spacing
        button_start_x = (actual_width - total_button_width) // 2
        buttons[0].rect.x = button_start_x
        buttons[1].rect.x = button_start_x + button_width + button_spacing
        buttons[2].rect.x = button_start_x + 2 * (button_width + button_spacing)

        # Update FPS
        frame_count += 1
        if current_time - fps_update_time >= 1.0:
            debug_info['fps'] = frame_count
            frame_count = 0
            fps_update_time = current_time

        # Update button hover states
        for button in buttons:
            button.check_hover(mouse_pos)
        for button in phone_buttons:
            button.check_hover(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                # Handle window resize from tiling WM
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_UP:
                    send_button_press(BTN_UP)
                elif event.key == pygame.K_DOWN:
                    send_button_press(BTN_DOWN)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    send_button_press(BTN_SELECT)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if current_time - last_click_time > CLICK_DEBOUNCE:
                    # Check device buttons
                    for button in buttons:
                        if button.check_click(mouse_pos):
                            button.is_pressed = True
                            send_button_press(button.gpio_pin)
                            last_click_time = current_time
                    # Check phone buttons
                    for button in phone_buttons:
                        if button.check_click(mouse_pos):
                            button.action()
                            last_click_time = current_time
            elif event.type == pygame.MOUSEBUTTONUP:
                for button in buttons:
                    button.is_pressed = False

        # Clear screen
        screen.fill(DARK_GRAY)

        # Draw title (use actual window width for centering)
        title = title_font.render("Pocket Ranger - Bobo", True, WHITE)
        title_rect = title.get_rect(center=(actual_width // 2, 30))
        screen.blit(title, title_rect)

        # Draw divider line underneath title
        divider_y = 55
        divider_margin = 100
        pygame.draw.line(screen, GRAY, (divider_margin, divider_y), (actual_width - divider_margin, divider_y), 2)

        # Read and draw OLED display
        fb = read_framebuffer()

        # Update debug info
        fb_path = "/tmp/ssd1306_fb"
        debug_info['fb_exists'] = os.path.exists(fb_path)
        if debug_info['fb_exists']:
            try:
                debug_info['fb_size'] = os.path.getsize(fb_path)
            except:
                debug_info['fb_size'] = 0

        if fb:
            debug_info['read_count'] += 1
            debug_info['last_read_time'] = datetime.now().strftime("%H:%M:%S")
        else:
            debug_info['error_count'] += 1

        draw_oled_display(screen, fb, oled_x, oled_y)

        # Draw GPIO wiring diagram (between display and buttons, use actual width)
        wiring_center_x = actual_width // 2
        wiring_y = oled_y + OLED_HEIGHT * OLED_SCALE + wiring_gap
        draw_gpio_wiring(screen, wiring_center_x, wiring_y, buttons)

        # Draw buttons
        for button in buttons:
            button.draw(screen, font)

        # Draw instructions
        inst_font = pygame.font.Font(None, 24)
        instructions = [
            "Click buttons or use keyboard: ↑ ↓ ENTER",
            "ESC or Q to quit"
        ]
        inst_y = button_y + button_height + 30
        for i, inst in enumerate(instructions):
            inst_surf = inst_font.render(inst, True, GRAY)
            inst_rect = inst_surf.get_rect(center=(actual_width // 2, inst_y + i * 25))
            screen.blit(inst_surf, inst_rect)

        # Draw parent base station and mobile app sections
        section_y = inst_y + 80
        phone_height_dim = 400
        phone_width_dim = 220
        section_spacing = 50

        # Calculate positions for two phone mockups side by side
        total_phone_width = phone_width_dim + section_spacing
        phone_start_x = (actual_width - total_phone_width) // 2

        # Draw mobile app phone mockup (right side - main interactive one)
        mobile_app_x = phone_start_x + section_spacing
        screen_rect, content_y, content_height = draw_phone_mockup(
            screen, mobile_app_x, section_y, phone_width_dim, phone_height_dim,
            phone_state, "Pocket Ranger"
        )

        # Draw content based on current screen
        info_font = pygame.font.Font(None, 20)
        label_font = pygame.font.Font(None, 22)

        if phone_state.current_screen == PhoneScreen.HOME:
            # Home screen - show child status
            status_y = content_y - 30
            child_name = label_font.render(f"Child: Bobo", True, WHITE)
            screen.blit(child_name, (screen_rect.x + 20, status_y))

            location = info_font.render(f"Location: {phone_state.child_location['status']}", True, (200, 200, 200))
            screen.blit(location, (screen_rect.x + 20, status_y + 25))

            last_update = info_font.render(f"Updated: {phone_state.last_update}", True, (150, 150, 150))
            screen.blit(last_update, (screen_rect.x + 20, status_y + 45))

        elif phone_state.current_screen == PhoneScreen.ALERTS:
            # Alert screen - show alert history
            alert_y = content_y - 30
            alert_label = label_font.render(f"Alerts Sent: {phone_state.alerts_sent}", True, WHITE)
            screen.blit(alert_label, (screen_rect.x + 20, alert_y))

            recent = info_font.render("Select an alert to send:", True, (200, 200, 200))
            screen.blit(recent, (screen_rect.x + 20, alert_y + 30))

        elif phone_state.current_screen == PhoneScreen.SETTINGS:
            # Settings screen
            settings_y = content_y - 30
            geofence_status = "Active" if phone_state.geofence_active else "Inactive"
            geofence_color = (100, 255, 100) if phone_state.geofence_active else (255, 100, 100)

            geofence_label = label_font.render(f"Geofence: {geofence_status}", True, geofence_color)
            screen.blit(geofence_label, (screen_rect.x + 20, settings_y))

        elif phone_state.current_screen == PhoneScreen.MAP:
            # Map screen - simple map visualization
            map_y = content_y - 30
            map_width = screen_rect.width - 40
            map_height = 150
            map_rect = pygame.Rect(screen_rect.x + 20, map_y, map_width, map_height)

            # Map background (simplified)
            pygame.draw.rect(screen, (50, 70, 50), map_rect, border_radius=5)
            pygame.draw.rect(screen, (100, 150, 100), map_rect, 2, border_radius=5)

            # Child marker
            marker_x = screen_rect.centerx
            marker_y = map_y + map_height // 2
            pygame.draw.circle(screen, (255, 100, 100), (marker_x, marker_y), 8)
            pygame.draw.circle(screen, WHITE, (marker_x, marker_y), 8, 2)

            # Location label
            loc_label = info_font.render("Child Location", True, WHITE)
            screen.blit(loc_label, (screen_rect.x + 20, map_y + map_height + 10))

        # Create phone buttons dynamically based on current screen
        phone_buttons = create_phone_buttons(phone_state, screen_rect, content_y)

        # Draw phone buttons
        button_font = pygame.font.Font(None, 24)
        for button in phone_buttons:
            button.draw(screen, button_font)

        # Debug panel hidden (can be enabled for troubleshooting if needed)
        # Keeping debug_info tracking in background for logging

        pygame.display.flip()
        clock.tick(30)  # 30 FPS

    logger.info("Viewer shutting down")
    pygame.quit()

if __name__ == "__main__":
    main()
