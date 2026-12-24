# =====================================================================
# input_data.py  -  THE NUMBERS YOU CAN CHANGE
# =====================================================================
# Units:  stresses in MPa  (1 MPa = 1 N/mm2)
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
