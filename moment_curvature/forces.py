# =====================================================================
# forces.py  -  THE AXIAL FORCE N
#
# Only N for now, without bending. So the whole section gets shorter
# (or longer) by the same amount: there is ONE strain for everything.
#
# axial_force:  you give a strain, it gives back N
# find_strain:  you give N, it gives back the strain
# element_stresses, bar_stresses:  the stress in every element and every bar
#
# N is in kN. Compression is positive, tension is negative.
# =====================================================================
import input_data
import materials
import section


def axial_force(strain, bars, values):
    """The force N that the section carries at this strain, in kN."""
    steel_area = section.steel_area(bars)
    # Where there is a bar there is no concrete, so we take that area out
    concrete_area = section.concrete_area() - steel_area

    concrete_force = materials.concrete_stress(strain, values) * concrete_area
    steel_force = materials.steel_stress(strain, values) * steel_area
    return (concrete_force + steel_force) / 1000       # N -> kN


def biggest_compression(bars, values):
    """The biggest N in compression. With N alone, the strain must not go
    over strain_c3 (Eurocode 2, 6.1(5))."""
    return axial_force(materials.concrete_strain_c3(), bars, values)


def biggest_tension(bars, values):
    """The biggest N in tension (a negative number). Only the steel works."""
    return axial_force(-materials.steel_strain_limit(values), bars, values)


def find_strain(applied_n, bars, values):
    """Find the strain where the section carries exactly applied_n.
    We guess the middle, look if N is too small or too big, and guess again."""
    low = -materials.steel_strain_limit(values)        # the most tension
    high = materials.concrete_strain_c3()              # the most compression

    for i in range(60):                    # 60 guesses are more than enough
        guess = (low + high) / 2
        if axial_force(guess, bars, values) < applied_n:
            low = guess                    # N is too small: look higher
        else:
            high = guess                   # N is too big: look lower
    return high


def element_stresses(strain, mesh, values):
    """The concrete stress in every element, in the same order as the mesh."""
    stresses = []
    for x, y, area in mesh:
        # Without bending, the strain is the same in every element.
        # With bending, it will depend on x and y.
        stresses.append(materials.concrete_stress(strain, values))
    return stresses


def bar_stresses(strain, bars, values):
    """The steel stress in every bar, in the same order as the bars."""
    stresses = []
    for x, y, diameter in bars:
        stresses.append(materials.steel_stress(strain, values))
    return stresses


def check_input(bars, values):
    """Stop with a clear message if the section cannot carry APPLIED_N."""
    most = biggest_compression(bars, values)
    least = biggest_tension(bars, values)
    if input_data.APPLIED_N > most:
        raise ValueError(f"APPLIED_N is too big. In compression this section "
                         f"carries at most {most:.1f} kN")
    if input_data.APPLIED_N < least:
        raise ValueError(f"APPLIED_N is too big. In tension this section "
                         f"carries at most {-least:.1f} kN")


def find_warnings(bars):
    """Return a list of messages about things the program does not do yet."""
    warnings = []
    if input_data.APPLIED_MX != 0 or input_data.APPLIED_MY != 0:
        warnings.append("APPLIED_MX and APPLIED_MY are not used yet, only N")

    # If the bars are not symmetrical, N alone also bends the section a little
    sum_x = 0
    sum_y = 0
    for x, y, diameter in bars:
        sum_x = sum_x + section.bar_area(diameter) * x
        sum_y = sum_y + section.bar_area(diameter) * y
    if abs(sum_x) > 1 or abs(sum_y) > 1:
        warnings.append("The bars are not symmetrical, so N also bends the section. "
                        "The program does not calculate this yet")
    return warnings
