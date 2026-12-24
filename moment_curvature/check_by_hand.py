# =====================================================================
# check_by_hand.py  -  COMPARES THE PROGRAM WITH HAND CALCULATIONS
# Run it after you change materials.py or section.py, to see if it still works.
# It sets its own numbers, so your input_data.py does not matter here.
# =====================================================================
import input_data
import materials
import section

input_data.FCK = 30
input_data.GAMMA_C = 1.5
input_data.ALPHA_CC = 1.0
input_data.FYK = 500
input_data.STEEL_CLASS = "B"
input_data.GAMMA_S = 1.15
input_data.ES = 200000


def compare(name, by_hand, by_program, allowed):
    if abs(by_hand - by_program) <= allowed:
        result = "OK"
    else:
        result = "NOT OK"
    print(f"{name:<46}{by_hand:>10.2f}{by_program:>10.2f}   {result}")


print(f"{'Check':<46}{'by hand':>10}{'program':>10}")

# Concrete C30/37, design values:  fcd = 1.0 * 30 / 1.5 = 20
concrete = materials.concrete_stress
compare("Concrete, strain  0.001   (20*1/1.75)", 11.43, concrete(0.001, "design"), 0.01)
compare("Concrete, strain  0.00175 (fcd)", 20.00, concrete(0.00175, "design"), 0.01)
compare("Concrete, strain  0.0035  (fcd)", 20.00, concrete(0.0035, "design"), 0.01)
compare("Concrete, strain  0.0036  (crushed)", 0.00, concrete(0.0036, "design"), 0.01)
compare("Concrete, strain -0.001   (tension)", 0.00, concrete(-0.001, "design"), 0.01)
compare("Concrete, strain  0.001   (30*1/1.75)", 17.14, concrete(0.001, "characteristic"), 0.01)
compare("Concrete, strain  0.002   (fck)", 30.00, concrete(0.002, "characteristic"), 0.01)

# Steel B500B, design values:  fyd = 500 / 1.15 = 434.78
steel = materials.steel_stress
input_data.STEEL_BRANCH = "horizontal"
compare("Steel, strain  0.001 (200000*0.001)", 200.00, steel(0.001, "design"), 0.01)
compare("Steel, strain -0.001 (tension)", -200.00, steel(-0.001, "design"), 0.01)
compare("Steel, strain  0.010 (fyd)", 434.78, steel(0.010, "design"), 0.01)
compare("Steel, strain  0.010 (fyk)", 500.00, steel(0.010, "characteristic"), 0.01)

input_data.STEEL_BRANCH = "inclined"
compare("Steel inclined, strain 0.045 (limit)", 465.93, steel(0.045, "design"), 0.01)
compare("Steel inclined, strain 0.046 (over limit)", 0.00, steel(0.046, "design"), 0.01)
compare("Steel inclined, strain 0.050 (1.08*500)", 540.00, steel(0.050, "characteristic"), 0.01)

# High strength concrete: strains printed in Table 3.1 (per mille).
# The table is rounded to one decimal, so we allow a difference of 0.05.
table = [(55, 1.8, 3.1), (60, 1.9, 2.9), (70, 2.0, 2.7), (80, 2.2, 2.6), (90, 2.3, 2.6)]
for fck, strain_c3, strain_cu3 in table:
    input_data.FCK = fck
    compare(f"fck = {fck}, strain c3 (Table 3.1)", strain_c3,
            materials.concrete_strain_c3() * 1000, 0.0501)
    compare(f"fck = {fck}, strain cu3 (Table 3.1)", strain_cu3,
            materials.concrete_strain_cu3() * 1000, 0.0501)

# ------------------------- THE SECTION --------------------------
# 300 x 500 mm, cover 30, stirrup 8, bars of 20 mm:
#     3 bottom, 3 top, 1 left, 1 right
input_data.WIDTH = 300
input_data.HEIGHT = 500
input_data.COVER = 30
input_data.STIRRUP_DIAMETER = 8
input_data.AGGREGATE_SIZE = 16
input_data.BAR_LAYOUT = "automatic"
input_data.BARS_BOTTOM = 3
input_data.BARS_TOP = 3
input_data.BARS_LEFT = 1
input_data.BARS_RIGHT = 1
input_data.DIAMETER_BOTTOM = 20
input_data.DIAMETER_TOP = 20
input_data.DIAMETER_LEFT = 20
input_data.DIAMETER_RIGHT = 20
input_data.PIECES_X = 30
input_data.PIECES_Y = 50

bars = section.make_bars()
section.check_bars(bars)
compare("Number of bars        (3+3+1+1)", 8, len(bars), 0)
compare("Bar 1, x              (-150+30+8+10)", -102, bars[0][0], 0.01)
compare("Bar 1, y              (-250+30+8+10)", -202, bars[0][1], 0.01)
compare("Bar 2, x              (middle)", 0, bars[1][0], 0.01)
compare("Bar 6, y              (250-30-8-10)", 202, bars[5][1], 0.01)
compare("Bar 7 (left), y       (half height)", 0, bars[6][1], 0.01)
compare("Bar 8 (right), x      (150-30-8-10)", 102, bars[7][0], 0.01)
compare("Free space, bars 1, 2 (102-20)", 82, section.clear_distance(bars[0], bars[1]), 0.01)
compare("Steel area, mm2       (8*3.1416*20*20/4)", 2513.27, section.steel_area(bars), 0.01)

# The pieces together must behave like the whole rectangle
pieces = section.make_pieces()
total = 0          # sum of the areas
first_x = 0        # sum of area * x, must be 0 because x starts at the centre
first_y = 0
inertia_x = 0      # sum of area * y * y, must be close to b*h*h*h/12
inertia_y = 0
for x, y, area in pieces:
    total = total + area
    first_x = first_x + area * x
    first_y = first_y + area * y
    inertia_x = inertia_x + area * y * y
    inertia_y = inertia_y + area * x * x
compare("Number of pieces      (30*50)", 1500, len(pieces), 0)
compare("Area of all pieces    (300*500)", 150000, total, 0.01)
compare("Sum of area * x       (centre)", 0, first_x, 0.01)
compare("Sum of area * y       (centre)", 0, first_y, 0.01)
# Here we allow 0.2 % difference, because the pieces are small but not zero
compare("Ix, 10^6 mm4          (300*500^3/12)", 3125, inertia_x / 1e6, 6.25)
compare("Iy, 10^6 mm4          (500*300^3/12)", 1125, inertia_y / 1e6, 2.25)

# Four bars in two pairs: 22 - 20 = 2 mm free in each pair, 21 mm are needed
close_bars = [(-11, -202, 20), (11, -202, 20), (-11, 202, 20), (11, 202, 20)]
compare("Warnings for a good section", 0, len(section.find_warnings(bars)), 0)
compare("Warnings for 2 pairs too close", 2, len(section.find_warnings(close_bars)), 0)
