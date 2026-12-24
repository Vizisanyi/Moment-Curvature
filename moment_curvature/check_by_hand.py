# =====================================================================
# check_by_hand.py  -  COMPARES THE PROGRAM WITH HAND CALCULATIONS
# Run it after you change materials.py, to see if it still works.
# It sets its own numbers, so your input_data.py does not matter here.
# =====================================================================
import input_data
import materials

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
