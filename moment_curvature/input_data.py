# =====================================================================
# input_data.py  -  THE NUMBERS YOU CAN CHANGE
# =====================================================================
# Units:  lengths in mm,  stresses in MPa  (1 MPa = 1 N/mm2)
# Strain: has no unit.  0.001 means 1 per mille, or 1 mm per metre.
# Signs:  compression is POSITIVE,  tension is NEGATIVE

# ---------- 1. Concrete ----------
FCK = 30               # characteristic strength (C30/37 -> write 30)
GAMMA_C = 1.5          # safety factor for concrete
ALPHA_CC = 1.0         # long-term factor (check your National Annex)

# ---------- 2. Reinforcing steel ----------
FYK = 500              # characteristic yield strength
STEEL_CLASS = "B"      # ductility class: "A", "B" or "C"
GAMMA_S = 1.15         # safety factor for steel
ES = 200000            # elastic modulus

# The part of the steel diagram after yielding (Eurocode 2, Figure 3.8):
# "horizontal" = flat line, no strain limit
# "inclined"   = the stress still grows a little, with a strain limit
STEEL_BRANCH = "horizontal"

# ---------- 3. Which strength do we use? ----------
# "design"         = with the safety factors (fcd and fyd)
# "characteristic" = without the safety factors (fck and fyk)
VALUES = "characteristic"

# ---------- 4. Strains you want to test ----------
# The program prints the stress for each strain in this list.
TEST_STRAINS = [-0.010, -0.002, -0.001, 0, 0.001, 0.00175, 0.003, 0.0035]

# ---------- 5. Concrete section ----------
WIDTH = 300            # b, from left to right
HEIGHT = 500           # h, from bottom to top
COVER = 30             # from the concrete face to the stirrup
STIRRUP_DIAMETER = 8   # used only to find where the bars are
AGGREGATE_SIZE = 16    # biggest stone, used only to check the bar spacing

# ---------- 6. Longitudinal bars ----------
# "automatic" = the program places the bars from the numbers below
# "custom"    = you write every bar yourself in CUSTOM_BARS
BAR_LAYOUT = "automatic"

BARS_BOTTOM = 3        # bars in the bottom row, corners included
DIAMETER_BOTTOM = 20
BARS_TOP = 3           # bars in the top row, corners included
DIAMETER_TOP = 20
BARS_LEFT = 1          # extra bars on the left side, between the two rows
DIAMETER_LEFT = 20
BARS_RIGHT = 1         # extra bars on the right side, between the two rows
DIAMETER_RIGHT = 20

# Used only when BAR_LAYOUT = "custom". One line is one bar: (x, y, diameter)
# x = 0, y = 0 is the centre of the section. x goes right, y goes up.
CUSTOM_BARS = [
    (-99.5, -199.5, 25),
    (0, -199.5, 25),
    (99.5, -199.5, 25),
    (-104, 204, 16),
    (104, 204, 16),
]

# ---------- 7. Mesh (the concrete is divided into small elements) ----------
ELEMENTS_X = 30        # number of elements along the width
ELEMENTS_Y = 50        # number of elements along the height

# ---------- 8. Applied forces (the loads on your section) ----------
# N is in kN:  plus = compression,  minus = tension
# Mx and My are in kNm. The program does NOT use them yet, only N.
APPLIED_N = 600
APPLIED_MX = 0
APPLIED_MY = 0
