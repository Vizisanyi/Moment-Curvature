# =====================================================================
# plots.py  -  DRAWS THE MATERIALS, THE SECTION AND THE FORCE N
# Every diagram gets its own window, where you can zoom and move around.
# Nothing is saved, unless you press the save button in the window.
# =====================================================================
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

import forces
import input_data
import materials

BLUE = "#2a78d6"
GREY = "#52514e"
CONCRETE = "#e4e2dc"

# Colours of the stress map: pale = no stress, dark = close to the strength
COMPRESSION_COLOURS = LinearSegmentedColormap.from_list(
    "compression", ["#efefef", "#2a78d6", "#0e3d7e"])
TENSION_AND_COMPRESSION_COLOURS = LinearSegmentedColormap.from_list(
    "tension and compression", ["#8c1c1d", "#dc3c3d", "#efefef", "#2a78d6", "#0e3d7e"])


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


def finish_diagram(title):
    """Add the titles, the axes and the grid."""
    plt.title(title)
    plt.xlabel("Strain (‰), compression is positive")
    plt.ylabel("Stress (MPa), compression is positive")
    plt.axhline(0, color=GREY, linewidth=0.8)
    plt.axvline(0, color=GREY, linewidth=0.8)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()


def plot_concrete():
    last = materials.concrete_strain_cu3()
    plt.figure("Concrete", figsize=(8, 5))
    draw_curve(materials.concrete_stress, "characteristic", -0.0005, last, GREY, "--")
    draw_curve(materials.concrete_stress, "design", -0.0005, last, BLUE, "-")
    finish_diagram(f"Concrete, fck = {input_data.FCK} MPa (Figure 3.4)")


def plot_steel():
    plt.figure("Steel", figsize=(8, 5))
    for values, colour, line in [("characteristic", GREY, "--"), ("design", BLUE, "-")]:
        last = materials.steel_strain_limit(values)
        draw_curve(materials.steel_stress, values, -last, last, colour, line)
    finish_diagram(f"Steel, fyk = {input_data.FYK} MPa, class {input_data.STEEL_CLASS}, "
                   f"{input_data.STEEL_BRANCH} branch (Figure 3.8)")


# ------------------------- THE SECTION --------------------------

def draw_concrete_and_bars(bars):
    """Draw the concrete rectangle and the bars, with their real size."""
    picture = plt.gca()
    width = input_data.WIDTH
    height = input_data.HEIGHT
    picture.add_patch(plt.Rectangle((-width / 2, -height / 2), width, height,
                                    facecolor=CONCRETE, edgecolor="black", linewidth=1.5))
    for x, y, diameter in bars:
        picture.add_patch(plt.Circle((x, y), diameter / 2, color=BLUE, zorder=3))
    return picture


def finish_section(picture, title):
    """Set the limits and add the titles."""
    space = 0.12 * max(input_data.WIDTH, input_data.HEIGHT)
    picture.set_xlim(-input_data.WIDTH / 2 - space, input_data.WIDTH / 2 + space)
    picture.set_ylim(-input_data.HEIGHT / 2 - space, input_data.HEIGHT / 2 + space)
    picture.set_aspect("equal")            # 1 mm is the same in x and in y
    picture.set_title(title)
    picture.set_xlabel("x (mm)")
    picture.set_ylabel("y (mm)")
    plt.tight_layout()


def plot_section(bars):
    """Draw the section with the stirrup and the bar numbers."""
    plt.figure("Section", figsize=(5, 5.5))
    picture = draw_concrete_and_bars(bars)

    # The stirrup, drawn as a line through its middle
    edge = input_data.COVER + input_data.STIRRUP_DIAMETER / 2
    stirrup_width = input_data.WIDTH - 2 * edge
    stirrup_height = input_data.HEIGHT - 2 * edge
    picture.add_patch(plt.Rectangle((-stirrup_width / 2, -stirrup_height / 2),
                                    stirrup_width, stirrup_height,
                                    fill=False, edgecolor=GREY, linewidth=1.5))

    # The two axes through the centre
    picture.axhline(0, color=GREY, linewidth=0.8, linestyle="--")
    picture.axvline(0, color=GREY, linewidth=0.8, linestyle="--")

    # The number of each bar, above or below it, towards the centre
    text_space = 0.03 * input_data.HEIGHT
    for i in range(len(bars)):
        x, y, diameter = bars[i]
        if y > 0:
            text_y = y - diameter / 2 - text_space
        else:
            text_y = y + diameter / 2 + text_space
        picture.text(x, text_y, str(i + 1), ha="center", va="center", fontsize=11,
                     bbox={"facecolor": CONCRETE, "edgecolor": "none", "pad": 1})

    finish_section(picture, f"Section {input_data.WIDTH} x {input_data.HEIGHT} mm, "
                   f"{len(bars)} bars")


def plot_mesh(bars):
    """Draw the mesh: the lines between the concrete elements."""
    plt.figure("Mesh", figsize=(5, 5.5))
    picture = draw_concrete_and_bars(bars)
    width = input_data.WIDTH
    height = input_data.HEIGHT
    for i in range(input_data.ELEMENTS_X + 1):
        x = -width / 2 + i * width / input_data.ELEMENTS_X
        plt.plot([x, x], [-height / 2, height / 2], color=GREY, linewidth=0.4)
    for j in range(input_data.ELEMENTS_Y + 1):
        y = -height / 2 + j * height / input_data.ELEMENTS_Y
        plt.plot([-width / 2, width / 2], [y, y], color=GREY, linewidth=0.4)
    finish_section(picture, f"Mesh of {input_data.ELEMENTS_X} x "
                   f"{input_data.ELEMENTS_Y} elements")


# ----------------------- THE AXIAL FORCE ------------------------

def plot_axial_force(bars, strain_found):
    """Draw N for many strains, and a point for your applied N."""
    values = input_data.VALUES
    strains = make_strains(-0.005, materials.concrete_strain_c3())
    axial_forces = [forces.axial_force(strain, bars, values) for strain in strains]
    per_mille = [strain * 1000 for strain in strains]

    plt.figure("Axial force", figsize=(8, 5))
    plt.plot(per_mille, axial_forces, color=BLUE, linewidth=2,
             label=f"N of the section ({values})")
    plt.plot(strain_found * 1000, input_data.APPLIED_N, "o", color="black", markersize=8,
             label=f"your N = {input_data.APPLIED_N} kN")
    finish_diagram("Axial force N, without bending")
    plt.ylabel("N (kN), compression is positive")
    plt.tight_layout()


# ------------------------ THE STRESS MAP ------------------------

def draw_element_stresses(picture, element_stresses, values):
    """Colour every concrete element by its stress."""
    width = input_data.WIDTH
    height = input_data.HEIGHT
    number_x = input_data.ELEMENTS_X
    number_y = input_data.ELEMENTS_Y

    # The lines between the elements
    lines_x = [-width / 2 + i * width / number_x for i in range(number_x + 1)]
    lines_y = [-height / 2 + j * height / number_y for j in range(number_y + 1)]

    # The mesh is one long list, column after column (see make_mesh).
    # The drawing needs a table: one line for each row, from bottom to top.
    table = []
    for j in range(number_y):
        row = []
        for i in range(number_x):
            row.append(element_stresses[i * number_y + j])
        table.append(row)

    colours = picture.pcolormesh(lines_x, lines_y, table, cmap=COMPRESSION_COLOURS,
                                 vmin=0, vmax=materials.concrete_strength(values),
                                 edgecolors="white", linewidth=0.2)
    picture.add_patch(plt.Rectangle((-width / 2, -height / 2), width, height,
                                    fill=False, edgecolor="black", linewidth=1.5))
    plt.colorbar(colours, ax=picture, label="Concrete stress (MPa)")


def draw_bar_stresses(picture, bars, bar_stresses, values):
    """Colour every bar by its stress, and write the stress next to it."""
    # The biggest stress the steel can have is the end of the colour scale
    biggest = materials.steel_stress(materials.steel_strain_limit(values), values)
    scale = plt.Normalize(-biggest, biggest)
    text_space = 0.03 * input_data.HEIGHT

    for i in range(len(bars)):
        x, y, diameter = bars[i]
        colour = TENSION_AND_COMPRESSION_COLOURS(scale(bar_stresses[i]))
        picture.add_patch(plt.Circle((x, y), diameter / 2, facecolor=colour,
                                     edgecolor="black", linewidth=1.2, zorder=3))
        if y > 0:
            text_y = y - diameter / 2 - text_space
        else:
            text_y = y + diameter / 2 + text_space
        picture.text(x, text_y, f"{bar_stresses[i]:.1f}", ha="center", va="center",
                     fontsize=9, zorder=4,
                     bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    colours = plt.cm.ScalarMappable(scale, TENSION_AND_COMPRESSION_COLOURS)
    plt.colorbar(colours, ax=picture, label="Steel stress (MPa), tension is negative")


def plot_stress_map(bars, element_stresses, bar_stresses):
    """Draw the section with every element and every bar coloured by its stress."""
    values = input_data.VALUES
    plt.figure("Stress map", figsize=(8, 6.5))
    picture = plt.gca()
    draw_element_stresses(picture, element_stresses, values)
    draw_bar_stresses(picture, bars, bar_stresses, values)
    finish_section(picture, f"Stress map for N = {input_data.APPLIED_N} kN\n"
                   f"biggest concrete stress: {max(element_stresses):.2f} MPa")


# ------------------------- THE WINDOWS --------------------------

def show_windows():
    """Open all the windows. The program waits here until you close them."""
    plt.show()
