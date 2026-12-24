# =====================================================================
# plots.py  -  DRAWS THE TWO MATERIAL DIAGRAMS
# The pictures are saved in the folder "results".
# =====================================================================
import os

import matplotlib.pyplot as plt

import input_data
import materials

FOLDER = "results"
BLUE = "#2a78d6"
GREY = "#52514e"


def make_strains(first, last):
    """Make a list of 501 equally spaced strains from first to last."""
    strains = []
    for i in range(501):
        strains.append(first + (last - first) * i / 500)
    return strains


def draw_curve(rule, values, first, last, colour, line):
    """Draw one stress-strain curve. rule = the function that gives stress."""
    strains = make_strains(first, last)
    stresses = [rule(strain, values) for strain in strains]
    per_mille = [strain * 1000 for strain in strains]
    plt.plot(per_mille, stresses, color=colour, linestyle=line, linewidth=2,
             label=values)


def finish_picture(title, file_name):
    """Add the titles and save the picture."""
    plt.title(title)
    plt.xlabel("Strain (‰), compression is positive")
    plt.ylabel("Stress (MPa), compression is positive")
    plt.axhline(0, color=GREY, linewidth=0.8)
    plt.axvline(0, color=GREY, linewidth=0.8)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    os.makedirs(FOLDER, exist_ok=True)
    plt.savefig(os.path.join(FOLDER, file_name), dpi=150)
    plt.close()


def plot_concrete():
    last = materials.concrete_strain_cu3()
    plt.figure(figsize=(8, 5))
    draw_curve(materials.concrete_stress, "characteristic", -0.0005, last, GREY, "--")
    draw_curve(materials.concrete_stress, "design", -0.0005, last, BLUE, "-")
    finish_picture(f"Concrete, fck = {input_data.FCK} MPa (Figure 3.4)", "concrete.png")


def plot_steel():
    plt.figure(figsize=(8, 5))
    for values, colour, line in [("characteristic", GREY, "--"), ("design", BLUE, "-")]:
        last = materials.steel_strain_limit(values)
        draw_curve(materials.steel_stress, values, -last, last, colour, line)
    finish_picture(f"Steel, fyk = {input_data.FYK} MPa, class {input_data.STEEL_CLASS}, "
                   f"{input_data.STEEL_BRANCH} branch (Figure 3.8)", "steel.png")
