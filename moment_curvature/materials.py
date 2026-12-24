# =====================================================================
# materials.py  -  THE MATERIAL RULES (EN 1992-1-1, Eurocode 2)
#
# You give a strain, the rule gives back a stress in MPa.
# Compression is positive, tension is negative.
#
# "values" is always one of these two words:
#     "design"          -> with safety factors
#     "characteristic"  -> without safety factors
# =====================================================================
import input_data

TINY = 1e-9        # protects us from very small rounding errors


# ------------------------- CONCRETE -------------------------
# Bi-linear diagram, Figure 3.4

def concrete_strength(values):
    """The highest stress the concrete can carry."""
    if values == "design":
        return input_data.ALPHA_CC * input_data.FCK / input_data.GAMMA_C
    else:
        return input_data.FCK


def concrete_strain_c3():
    """Strain where the flat part begins (Table 3.1)."""
    fck = input_data.FCK
    if fck <= 50:
        return 0.00175
    else:
        return (1.75 + 0.55 * (fck - 50) / 40) / 1000


def concrete_strain_cu3():
    """Strain where the concrete crushes (Table 3.1)."""
    fck = input_data.FCK
    if fck <= 50:
        return 0.0035
    else:
        return (2.6 + 35 * ((90 - fck) / 100) ** 4) / 1000


def concrete_stress(strain, values):
    """Stress in the concrete for a given strain."""
    fc = concrete_strength(values)
    strain_c3 = concrete_strain_c3()
    strain_cu3 = concrete_strain_cu3()

    if strain <= 0:
        return 0.0                         # tension: concrete is cracked
    elif strain < strain_c3:
        return fc * strain / strain_c3     # straight line going up
    elif strain <= strain_cu3 + TINY:
        return fc                          # flat part
    else:
        return 0.0                         # crushed


# -------------------------- STEEL ---------------------------
# Diagram of Figure 3.8, the same in tension and in compression

def steel_strength(values):
    """The stress where the steel starts to yield."""
    if values == "design":
        return input_data.FYK / input_data.GAMMA_S
    else:
        return input_data.FYK


def steel_yield_strain(values):
    """The strain where the steel starts to yield."""
    return steel_strength(values) / input_data.ES


def steel_k():
    """k = ft / fy, how much stronger the steel gets (Table C.1)."""
    if input_data.STEEL_CLASS == "A":
        return 1.05
    elif input_data.STEEL_CLASS == "B":
        return 1.08
    else:
        return 1.15


def steel_strain_uk():
    """Characteristic strain at the highest force (Table C.1)."""
    if input_data.STEEL_CLASS == "A":
        return 0.025
    elif input_data.STEEL_CLASS == "B":
        return 0.050
    else:
        return 0.075


def steel_strain_limit(values):
    """The biggest strain allowed on the inclined branch."""
    if values == "design":
        return 0.9 * steel_strain_uk()
    else:
        return steel_strain_uk()


def steel_stress(strain, values):
    """Stress in a steel bar for a given strain."""
    fy = steel_strength(values)
    yield_strain = steel_yield_strain(values)
    current_strain = abs(strain)           # strain of the bar, without its minus sign

    if current_strain <= yield_strain:
        stress = input_data.ES * current_strain      # elastic part
    elif input_data.STEEL_BRANCH == "horizontal":
        stress = fy                                  # flat part, no strain limit
    elif current_strain <= steel_strain_limit(values) + TINY:
        progress = (current_strain - yield_strain) / (steel_strain_uk() - yield_strain)
        stress = fy + (steel_k() - 1) * fy * progress
    else:
        stress = 0.0                                 # over the strain limit

    if strain < 0:
        return -stress                     # tension
    else:
        return stress                      # compression


# ----------------------- INPUT CHECK ------------------------

def check_input():
    """Stop with a clear message if a number in input_data.py is wrong."""
    if input_data.FCK < 12 or input_data.FCK > 90:
        raise ValueError("FCK must be between 12 and 90 MPa")
    if input_data.FYK < 400 or input_data.FYK > 600:
        raise ValueError("FYK must be between 400 and 600 MPa")
    if input_data.STEEL_CLASS not in ["A", "B", "C"]:
        raise ValueError('STEEL_CLASS must be "A", "B" or "C"')
    if input_data.STEEL_BRANCH not in ["horizontal", "inclined"]:
        raise ValueError('STEEL_BRANCH must be "horizontal" or "inclined"')
    if input_data.VALUES not in ["design", "characteristic"]:
        raise ValueError('VALUES must be "design" or "characteristic"')
