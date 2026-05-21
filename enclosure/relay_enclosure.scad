// ============================================================
// Pocket Ranger — Ranger Relay Weatherproof Enclosure
// Heltec WiFi LoRa 32 V4 + LiPo Battery
// IP65 rated, roof-mountable
//
// Print settings:
//   Material : PETG (weather & UV resistant)
//   Perimeters: 4+ for waterproof walls
//   Infill   : 30% gyroid
//   Layer    : 0.2mm
//
// Lid options:
//   A) Print lid in clear PETG — OLED visible through material
//   B) Print lid in any colour, glue 1.5mm acrylic into OLED cutout
//
// Gasket: 2.5mm silicone O-ring cord, glued into groove with
//         RTV silicone. Length = 2*(INT_L + INT_W) + ~10mm
//
// Hardware:
//   4× M3×12 socket head screws
//   4× M3 heat-set inserts (e.g. Ruthex RX-M3×5.7)
//   1× PG7 cable gland  (solar cable)
//   1× SMA bulkhead female-female passthrough (antenna)
//   2× M4×30 screws + rawlplugs for roof mounting
// ============================================================

// ── Board: Heltec WiFi LoRa 32 V4 ────────────────────────
// Both sides photographed against ruler — April 2026.
// OLED IS integrated on the board (plastic-housed module, faces up).
// In photo 1 it was detached to show the cable; photo 2 shows normal state.
BOARD_L      = 52.0;  // PCB + USB-C overhang (~5.2cm on ruler)
BOARD_W      = 25.0;  // PCB width (spec 25.4mm)
BOARD_PCB_T  =  1.6;  // PCB thickness
BOARD_COMP_H = 11.0;  // OLED plastic housing above PCB (tallest item)

// Heltec V4 mounting hole centres (~45mm × 20mm pattern)
BOARD_HOLE_L = 45.0;
BOARD_HOLE_W = 20.0;

// ── OLED (integrated, faces UP toward lid) ────────────────
// OLED plastic housing is wider than the PCB (~30mm vs 25mm).
// Active display: ~24×13mm, centred at ~17mm from the left (non-USB-C) end.
// Offset from board centre along length = 17 - (52/2) = -9mm
OLED_MODULE_W = 30.0;  // OLED housing width (extends ~2.5mm each side of PCB)
OLED_WIN_L    = 24.0;  // visible display area width
OLED_WIN_W    = 13.0;  // visible display area height

// ── Battery (adjust to your LiPo) ────────────────────────
// 3.7V LiPo with SH1.25-2P connector (same as Heltec's solar port)
BAT_L =  52.0;
BAT_W =  34.0;
BAT_H =   8.0;  // ~2500mAh; use 5.0 for 1000mAh, 12.0 for 5000mAh

// ── OLED window position in lid ───────────────────────────
// OLED sits at ~17mm from board left end; board centre is at 26mm.
// Offset from lid centre = -9mm (toward non-USB-C / solar-cable end).
// Tune after first print if window doesn't align with display.
OLED_DX = -9.0;  // along length axis (negative = toward solar wall)
OLED_DY =  0.0;  // along width axis  (centred)

// ── Structure ─────────────────────────────────────────────
WALL    = 3.0;   // wall & lid plate thickness
FLOOR   = 3.5;   // base floor thickness
PAD     = 5.0;   // clearance around board/battery on each side
STANDOFF_H = BAT_H + 2.0;  // board standoff height (board clears battery)
STANDOFF_OD =  6.0;
INSERT_ID   =  4.2;  // M3 Ruthex heat insert bore (adjust per brand)

// ── Lid ──────────────────────────────────────────────────
LID_H     = 5.0;   // lid plate thickness
LID_LIP   = 3.0;   // lip depth (fits inside box, compresses gasket)
LID_FIT   = 0.3;   // lip fit clearance each side

// ── Gasket ───────────────────────────────────────────────
GK_D        = 2.5;           // silicone cord diameter
GK_GROOVE_W = GK_D + 0.4;   // groove width  (cord + small clearance)
GK_GROOVE_D = GK_D * 0.55;  // groove depth  (cord compresses ~45%)
GK_INSET    = 1.5;           // outer wall thickness before groove starts
                              // (was (WALL-GK_GROOVE_W)/2 = 0.05mm — too thin)

// ── Lid Screws ───────────────────────────────────────────
BOSS_OD  = 7.0;   // screw boss OD
SCREW_CL = 3.4;   // M3 clearance hole in lid

// ── External Connectors ──────────────────────────────────
PG7_D = 12.5;  // PG7 cable gland thread OD  (solar cable)
SMA_D =  6.5;  // SMA bulkhead hole diameter  (LoRa antenna)

// ── Roof Mounting Flanges ────────────────────────────────
FLANGE_T   = 4.0;   // flange thickness
FLANGE_EXT = 14.0;  // extension beyond box rear wall
MOUNT_D    = 4.5;   // M4 hole for roof screws

// ── Derived ──────────────────────────────────────────────
// Width must clear the OLED housing (30mm) and battery, not just PCB
INT_L = max(BOARD_L, BAT_L) + PAD * 2;
INT_W = max(OLED_MODULE_W, BOARD_W, BAT_W) + PAD * 2;
INT_H = STANDOFF_H + BOARD_PCB_T + BOARD_COMP_H + 2.0; // +2 top air gap

EXT_L = INT_L + WALL * 2;
EXT_W = INT_W + WALL * 2;
BOX_H = FLOOR + INT_H;

// Boss corner positions (relative to interior XY origin)
BOSS_X = [BOSS_OD/2, INT_L - BOSS_OD/2];
BOSS_Y = [BOSS_OD/2, INT_W - BOSS_OD/2];

// Heights of features along Z (from interior floor = 0)
Z_BAT_TOP    = BAT_H;
Z_BOARD_BOT  = STANDOFF_H + BOARD_PCB_T;
Z_BOARD_TOP  = Z_BOARD_BOT + BOARD_COMP_H;
// Connector holes exit at board mid-height on the wall
Z_CONN       = STANDOFF_H + BOARD_PCB_T + 4.0;

$fn = 48;

// ══════════════════════════════════════════════════════════
// BOX BODY
// ══════════════════════════════════════════════════════════

module box() {
    difference() {
        cube([EXT_L, EXT_W, BOX_H]);

        // ── Interior cavity ──
        translate([WALL, WALL, FLOOR])
            cube([INT_L, INT_W, INT_H + 1]);

        // ── Solar cable gland — left wall, centred width ──
        // Wires route internally to Heltec's SOLAR SH1.25-2P port
        translate([-1, EXT_W/2, FLOOR + Z_CONN])
            rotate([0, 90, 0])
            cylinder(d=PG7_D, h=WALL+2);

        // ── SMA antenna bulkhead — right wall ──
        // Mount a female–female SMA bulkhead; pigtail connects to board
        translate([EXT_L-WALL-1, EXT_W*0.35, FLOOR + Z_CONN + 2])
            rotate([0, 90, 0])
            cylinder(d=SMA_D, h=WALL+2);
    }

    // ── Board standoffs (M3 heat inserts, 4 corners) ──
    translate([WALL + INT_L/2, WALL + INT_W/2, FLOOR])
        board_standoffs();

    // ── Lid screw bosses (M3 heat inserts, 4 corners) ──
    translate([WALL, WALL, FLOOR])
        screw_bosses();

    // ── Roof mounting flanges ──
    mounting_flanges();
}

module board_standoffs() {
    for (x = [-BOARD_HOLE_L/2, BOARD_HOLE_L/2])
        for (y = [-BOARD_HOLE_W/2, BOARD_HOLE_W/2])
            translate([x, y, 0])
                difference() {
                    cylinder(d=STANDOFF_OD, h=STANDOFF_H);
                    cylinder(d=INSERT_ID,   h=STANDOFF_H + 1);
                }
}

module screw_bosses() {
    for (x = BOSS_X)
        for (y = BOSS_Y)
            translate([x, y, 0])
                difference() {
                    cylinder(d=BOSS_OD, h=INT_H);
                    cylinder(d=INSERT_ID, h=INT_H + 1);
                }
}

module mounting_flanges() {
    // Two flanges on rear wall (Y = EXT_W face), spaced 25% from ends
    flange_l = 20.0;
    for (x = [EXT_L * 0.2, EXT_L * 0.8 - flange_l])
        translate([x, EXT_W, 0])
            difference() {
                cube([flange_l, FLANGE_EXT, FLANGE_T]);
                translate([flange_l/2, FLANGE_EXT * 0.6, -1])
                    cylinder(d=MOUNT_D, h=FLANGE_T + 2);
            }
}

// ══════════════════════════════════════════════════════════
// LID
// ══════════════════════════════════════════════════════════
// OLED is integrated on the board facing UP — lid just needs a window.
//
// Two print options:
//   A) Clear PETG lid — display readable through 1.2mm of material
//   B) Opaque PETG — cut/glue a 1.5mm acrylic piece (OLED_WIN_L × OLED_WIN_W)
//      into the window cutout using RTV silicone (keeps IP65 seal)

module lid() {
    // Window centre: lid centre offset by OLED's position on the board
    cx = EXT_L / 2 + OLED_DX;
    cy = EXT_W / 2 + OLED_DY;

    difference() {
        union() {
            // Lid plate
            cube([EXT_L, EXT_W, LID_H]);

            // Lip (fits inside box, compresses gasket against rim)
            translate([WALL + LID_FIT, WALL + LID_FIT, -LID_LIP])
                cube([INT_L - LID_FIT*2, INT_W - LID_FIT*2, LID_LIP]);
        }

        // ── Gasket groove (underside of lid plate, over box rim) ──
        // Z = -0.1 cuts from the bottom face upward → groove on inside of lid
        translate([GK_INSET, GK_INSET, -0.1])
            gasket_loop(EXT_L - GK_INSET*2, EXT_W - GK_INSET*2,
                        GK_GROOVE_W, GK_GROOVE_D);

        // ── OLED window ──
        // Option A (clear PETG): leave as-is — 1.2mm thin wall over display.
        // Option B (acrylic insert): deepen cut to LID_H by removing the
        //   1.2mm floor — just change the Z offset below to 0.
        translate([cx - OLED_WIN_L/2, cy - OLED_WIN_W/2, 1.2])
            cube([OLED_WIN_L, OLED_WIN_W, LID_H]);  // stops 1.2mm from outer face

        // ── M3 screw clearance holes (align with bosses) ──
        translate([WALL, WALL, -LID_LIP - 1])
            for (x = BOSS_X)
                for (y = BOSS_Y)
                    translate([x, y, 0])
                        cylinder(d=SCREW_CL, h=LID_H + LID_LIP + 2);
    }
}

// Rectangular loop groove for silicone cord
module gasket_loop(l, w, gw, gd) {
    difference() {
        cube([l, w, gd + 0.1]);
        translate([gw, gw, -0.1])
            cube([l - gw*2, w - gw*2, gd + 0.3]);
    }
}

// ══════════════════════════════════════════════════════════
// RENDER
// ══════════════════════════════════════════════════════════
// Uncomment ONE section at a time for slicing, or leave both
// for a preview. Export box and lid as separate STLs.

// Box body
box();

// Lid — offset above box for preview
translate([0, 0, BOX_H + 20])
    lid();

// Ghost previews — board PCB (green), OLED module (yellow), battery (blue)
%translate([WALL + INT_L/2 - BOARD_L/2, WALL + INT_W/2 - BOARD_W/2, FLOOR + STANDOFF_H])
    color("green", 0.5) cube([BOARD_L, BOARD_W, BOARD_PCB_T]);

// OLED module: 30mm wide, ~35mm long, left ~60% of board
%translate([WALL + INT_L/2 + OLED_DX - OLED_WIN_L/2 - 5,
            WALL + INT_W/2 - OLED_MODULE_W/2,
            FLOOR + STANDOFF_H + BOARD_PCB_T])
    color("yellow", 0.4) cube([35, OLED_MODULE_W, BOARD_COMP_H]);

%translate([WALL + INT_L/2 - BAT_L/2, WALL + INT_W/2 - BAT_W/2, FLOOR])
    color("blue", 0.3) cube([BAT_L, BAT_W, BAT_H]);
