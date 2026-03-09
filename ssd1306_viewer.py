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
OLED_SCALE = 6  # Scale up the OLED display

# Window dimensions - optimized for single unit display
WINDOW_WIDTH = 1000  # Appropriate width for single display with wiring
WINDOW_HEIGHT = 850  # Compact height for horizontal pin layout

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

    # Title
    title = title_font.render("ESP32-WROOM-32 Pin Layout", True, WHITE)
    title_rect = title.get_rect(center=(center_x, y_offset))
    screen.blit(title, title_rect)

    y_offset += 25

    # Heltec WiFi Kit 32 board (horizontal orientation - pins on top and bottom)
    module_width = 600  # Narrower to give wire routing space on sides
    module_height = 100  # Short height since pins go horizontal
    module_x = center_x - module_width // 2
    module_y = y_offset

    # Draw module body
    pygame.draw.rect(screen, (30, 30, 60), (module_x, module_y, module_width, module_height), border_radius=5)
    pygame.draw.rect(screen, WHITE, (module_x, module_y, module_width, module_height), 2, border_radius=5)

    # Module label
    module_label = small_font.render("Heltec WiFi Kit 32", True, WHITE)
    module_label_rect = module_label.get_rect(center=(center_x, module_y + 15))
    screen.blit(module_label, module_label_rect)

    # Pin 1 indicator (dot)
    pygame.draw.circle(screen, WHITE, (module_x + 15, module_y + 10), 3)

    # Left side pins (Heltec WiFi Kit 32 layout - 20 pins)
    left_pins = [
        "3V3", "GND", "D15", "D2", "D4", "RX0", "TX0", "D22", "D23",
        "D18", "D19", "D21", "RX2", "TX2", "D13", "D12", "D14",
        "D27", "D26", "D25"
    ]

    # Right side pins (Heltec WiFi Kit 32 layout - 20 pins)
    right_pins = [
        "5V", "GND", "D17", "D16", "D5", "D33", "D32", "D35", "D34",
        "Vext", "D21", "D36", "D37", "D38", "D39", "VBAT", "RST",
        "EN", "3V3", "GND"
    ]

    pin_spacing = 30  # Horizontal spacing between pins (reduced for narrower board)
    pin_start_x = module_x + 20  # Start pins closer to edge
    pin_size = 5  # Pin circle size

    # Draw top row pins (left side pins rotated 90°)
    for i, pin_name in enumerate(left_pins):
        pin_x = pin_start_x + i * pin_spacing
        pin_y = module_y

        # Check if this is one of our active GPIO pins or GND pin
        is_active = pin_name in ["D25", "D26", "D27"]
        is_gnd = (pin_name == "GND" and i == 1)  # Highlight the GND pin used for return
        color = active_pin_color if is_active else ((200, 200, 200) if is_gnd else pin_color)

        pygame.draw.circle(screen, color, (pin_x, pin_y), pin_size)

        # Pin label above pin
        label_clr = color if (is_active or is_gnd) else label_color
        label = tiny_font.render(pin_name, True, label_clr)
        label_rect = label.get_rect(center=(pin_x, pin_y - 12))
        screen.blit(label, label_rect)

    # Draw bottom row pins (right side pins rotated 90°)
    for i, pin_name in enumerate(right_pins):
        pin_x = pin_start_x + i * pin_spacing
        pin_y = module_y + module_height

        is_active = False
        color = pin_color

        pygame.draw.circle(screen, color, (pin_x, pin_y), pin_size)

        # Pin label below pin
        label = tiny_font.render(pin_name, True, label_color)
        label_rect = label.get_rect(center=(pin_x, pin_y + 12))
        screen.blit(label, label_rect)

    # Draw wires from active GPIO pins to actual interactive buttons (avoiding overlaps)
    gpio_pin_mapping = {
        25: {"pin_index": 19, "label": "D25", "wire_offset": 0},  # UP button - last pin on top row
        26: {"pin_index": 18, "label": "D26", "wire_offset": 30},  # DOWN button - offset by 30px
        27: {"pin_index": 17, "label": "D27", "wire_offset": 60},  # SELECT button - offset by 60px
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

            # Intermediate Y position to avoid wire overlap
            intermediate_y = module_y + module_height + 20 + config["wire_offset"]

            # Wire from GPIO pin to button (blue wire) with vertical offsets to avoid overlap
            # Go down from pin
            pygame.draw.line(screen, wire_color, (pin_x, pin_y), (pin_x, intermediate_y), 2)
            # Go horizontally to button column
            pygame.draw.line(screen, wire_color, (pin_x, intermediate_y), (button_center_x, intermediate_y), 2)
            # Go down to button
            pygame.draw.line(screen, wire_color, (button_center_x, intermediate_y), (button_center_x, button_top_y), 2)

    # Ground rail below the actual buttons
    if buttons:
        first_button = buttons[0]
        last_button = buttons[-1]
        gnd_y = first_button.rect.y + first_button.rect.height + 15
        gnd_start_x = first_button.rect.x - 20
        gnd_end_x = last_button.rect.x + last_button.rect.width + 20

        # Draw ground wires from each button to ground rail
        for button in buttons:
            button_center_x = button.rect.x + button.rect.width // 2
            button_bottom_y = button.rect.y + button.rect.height
            # Ground wire from bottom of button to rail
            pygame.draw.line(screen, (150, 150, 150), (button_center_x, button_bottom_y), (button_center_x, gnd_y), 3)

        # Ground rail
        pygame.draw.line(screen, (150, 150, 150), (gnd_start_x, gnd_y), (gnd_end_x, gnd_y), 3)

        # Wire from ground rail back to GND pin on board (top row, horizontal layout)
        gnd_pin_index = 1  # GND is the second pin on top row
        gnd_pin_x = pin_start_x + gnd_pin_index * pin_spacing
        gnd_pin_y = module_y  # Top row

        # Draw ground return wire (gray color) with jumps where it crosses signal wires
        gnd_wire_color = (150, 150, 150)
        # From center of ground rail, go up
        rail_center_x = (gnd_start_x + gnd_end_x) // 2

        # Collect crossing points for wire jumps
        gnd_vertical_crossings = []  # Where ground vertical wire crosses signal horizontal wires
        gnd_horizontal_crossings = []  # Where ground horizontal wire crosses signal vertical wires

        # Check crossings with signal wires
        for button in buttons:
            if button.gpio_pin in gpio_pin_mapping:
                config = gpio_pin_mapping[button.gpio_pin]
                pin_x = pin_start_x + config["pin_index"] * pin_spacing
                button_center_x = button.rect.x + button.rect.width // 2
                intermediate_y = module_y + module_height + 20 + config["wire_offset"]

                # Check if ground vertical wire crosses this signal's horizontal segment
                if min(pin_x, button_center_x) <= rail_center_x <= max(pin_x, button_center_x):
                    gnd_vertical_crossings.append(intermediate_y)

                # Check if ground horizontal wire crosses signal's vertical down-to-button segment
                horizontal_y = gnd_pin_y - 30
                if button_center_x != rail_center_x:  # Not the same vertical line
                    if min(rail_center_x, gnd_pin_x) <= button_center_x <= max(rail_center_x, gnd_pin_x):
                        if intermediate_y <= horizontal_y <= button.rect.y:
                            gnd_horizontal_crossings.append((button_center_x, horizontal_y))

        # Draw ground vertical wire with jumps
        prev_y = gnd_y
        jump_gap = 6  # Gap before/after jump arc
        for cross_y in sorted(gnd_vertical_crossings):
            # Draw up to crossing
            pygame.draw.line(screen, gnd_wire_color, (rail_center_x, prev_y), (rail_center_x, cross_y - jump_gap), 3)
            # Draw jump arc (larger and more visible)
            draw_wire_jump(screen, rail_center_x, cross_y, 'vertical', gnd_wire_color, 12)
            prev_y = cross_y + jump_gap
        # Draw remaining vertical segment
        pygame.draw.line(screen, gnd_wire_color, (rail_center_x, prev_y), (rail_center_x, gnd_pin_y - 30), 3)

        # Draw ground horizontal wire with jumps
        prev_x = rail_center_x
        for cross_x, cross_y in sorted(gnd_horizontal_crossings):
            # Draw to crossing
            pygame.draw.line(screen, gnd_wire_color, (prev_x, gnd_pin_y - 30), (cross_x - jump_gap, gnd_pin_y - 30), 3)
            # Draw jump arc (larger and more visible)
            draw_wire_jump(screen, cross_x, gnd_pin_y - 30, 'horizontal', gnd_wire_color, 12)
            prev_x = cross_x + jump_gap
        # Draw remaining horizontal segment to GND pin
        pygame.draw.line(screen, gnd_wire_color, (prev_x, gnd_pin_y - 30), (gnd_pin_x, gnd_pin_y - 30), 3)

        # Connect up to GND pin
        pygame.draw.line(screen, gnd_wire_color, (gnd_pin_x, gnd_pin_y - 30), (gnd_pin_x, gnd_pin_y), 3)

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
    wiring_gap = 35  # Increased gap between OLED and wiring
    wiring_height = 160  # Compact height for horizontal pin layout

    # Buttons positioned after wiring with small gap
    button_gap = 30  # Increased gap between wiring and buttons
    button_width = 150
    button_height = 80
    button_spacing = 50
    button_y = oled_y + OLED_HEIGHT * OLED_SCALE + wiring_gap + wiring_height + button_gap

    total_button_width = 3 * button_width + 2 * button_spacing
    button_start_x = (WINDOW_WIDTH - total_button_width) // 2

    buttons = [
        Button(button_start_x, button_y, button_width, button_height, "UP ▲", BTN_UP),
        Button(button_start_x + button_width + button_spacing, button_y,
               button_width, button_height, "DOWN ▼", BTN_DOWN),
        Button(button_start_x + 2 * (button_width + button_spacing), button_y,
               button_width, button_height, "SELECT ✓", BTN_SELECT),
    ]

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

        # Update FPS
        frame_count += 1
        if current_time - fps_update_time >= 1.0:
            debug_info['fps'] = frame_count
            frame_count = 0
            fps_update_time = current_time

        # Update button hover states
        for button in buttons:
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
                    for button in buttons:
                        if button.check_click(mouse_pos):
                            button.is_pressed = True
                            send_button_press(button.gpio_pin)
                            last_click_time = current_time
            elif event.type == pygame.MOUSEBUTTONUP:
                for button in buttons:
                    button.is_pressed = False

        # Clear screen
        screen.fill(DARK_GRAY)

        # Draw title (use actual window width for centering)
        title = title_font.render("Pocket Ranger Emulator", True, WHITE)
        title_rect = title.get_rect(center=(actual_width // 2, 30))
        screen.blit(title, title_rect)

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

        # Debug panel hidden (can be enabled for troubleshooting if needed)
        # Keeping debug_info tracking in background for logging

        pygame.display.flip()
        clock.tick(30)  # 30 FPS

    logger.info("Viewer shutting down")
    pygame.quit()

if __name__ == "__main__":
    main()
