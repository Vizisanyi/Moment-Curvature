# =====================================================================
# check_by_hand.py  -  COMPARES THE PROGRAM WITH HAND CALCULATIONS
# Run it after you change materials.py, section.py or forces.py, to see if it still works.
# It sets its own numbers, so your input_data.py does not matter here.
# =====================================================================
import forces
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
input_data.ELEMENTS_X = 30
input_data.ELEMENTS_Y = 50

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

# The elements together must behave like the whole rectangle
mesh = section.make_mesh()
total = 0          # sum of the areas
first_x = 0        # sum of area * x, must be 0 because x starts at the centre
first_y = 0
inertia_x = 0      # sum of area * y * y, must be close to b*h*h*h/12
inertia_y = 0
for x, y, area in mesh:
    total = total + area
    first_x = first_x + area * x
    first_y = first_y + area * y
    inertia_x = inertia_x + area * y * y
    inertia_y = inertia_y + area * x * x
compare("Number of elements    (30*50)", 1500, len(mesh), 0)
compare("Area of all elements  (300*500)", 150000, total, 0.01)
compare("Sum of area * x       (centre)", 0, first_x, 0.01)
compare("Sum of area * y       (centre)", 0, first_y, 0.01)
# Here we allow 0.2 % difference, because the elements are small but not zero
compare("Ix, 10^6 mm4          (300*500^3/12)", 3125, inertia_x / 1e6, 6.25)
compare("Iy, 10^6 mm4          (500*300^3/12)", 1125, inertia_y / 1e6, 2.25)

# Four bars in two pairs: 22 - 20 = 2 mm free in each pair, 21 mm are needed
close_bars = [(-11, -202, 20), (11, -202, 20), (-11, 202, 20), (11, 202, 20)]
compare("Warnings for a good section", 0, len(section.find_warnings(bars)), 0)
compare("Warnings for 2 pairs too close", 2, len(section.find_warnings(close_bars)), 0)

# ----------------------- THE AXIAL FORCE N ------------------------
# The same section and bars as above, C30/37, B500, characteristic values.
# Steel area 2513.27 mm2, concrete area 150000 - 2513.27 = 147486.73 mm2
input_data.FCK = 30
input_data.STEEL_BRANCH = "horizontal"
values = "characteristic"

compare("N for strain  0.001   (2528.3+502.7)", 3031.00,
        forces.axial_force(0.001, bars, values), 0.01)
compare("N for strain -0.001   (-200*2513.27)", -502.65,
        forces.axial_force(-0.001, bars, values), 0.01)
compare("Biggest compression   (4424.6+879.6)", 5304.25,
        forces.biggest_compression(bars, values), 0.01)
compare("Biggest tension       (-500*2513.27)", -1256.64,
        forces.biggest_tension(bars, values), 0.01)

# Now the other way: N is known and the program looks for the strain.
# These strains are shown in millionths (0.001 is 1000 millionths).
# At strain 0.001 the section carries 3031 kN, so for 600 kN we need less
compare("Strain for N =  600   (600/3031.00*1000)", 197.95,
        forces.find_strain(600, bars, values) * 1e6, 0.01)
compare("Strain for N = -300   (-300/502.65*1000)", -596.83,
        forces.find_strain(-300, bars, values) * 1e6, 0.01)
compare("Strain for N =    0", 0, forces.find_strain(0, bars, values) * 1e6, 0.01)

# ------------------------- THE STRESS MAP --------------------------
# N = 600 kN gives the strain 0.00019795 (see above)
mesh = section.make_mesh()
strain = forces.find_strain(600, bars, values)
in_elements = forces.element_stresses(strain, mesh, values)
in_bars = forces.bar_stresses(strain, bars, values)
compare("Map: number of element stresses (30*50)", 1500, len(in_elements), 0)
compare("Map: number of bar stresses", 8, len(in_bars), 0)
compare("Map: concrete, N = 600 (30*0.19795/1.75)", 3.39, in_elements[0], 0.01)
compare("Map: bars, N = 600     (200000*0.00019795)", 39.59, in_bars[0], 0.01)

# Add stress * area over the whole map. The result must be N again.
total = 0
for i in range(len(mesh)):
    x, y, area = mesh[i]
    total = total + in_elements[i] * area
for i in range(len(bars)):
    x, y, diameter = bars[i]
    # Where there is a bar there is no concrete, so we take that stress out
    total = total + (in_bars[i] - in_elements[0]) * section.bar_area(diameter)
compare("Map: all the forces together, kN", 600, total / 1000, 0.01)

strain = forces.find_strain(-300, bars, values)
compare("Map: concrete, N = -300 (cracked)", 0,
        forces.element_stresses(strain, mesh, values)[0], 0.01)
compare("Map: bars, N = -300    (-300000/2513.27)", -119.37,
        forces.bar_stresses(strain, bars, values)[0], 0.01)
