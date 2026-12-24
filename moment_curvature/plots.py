# =====================================================================
# plots.py  -  DRAWS THE MATERIAL DIAGRAMS AND THE SECTION
# The pictures are saved in the folder "results".
# =====================================================================
import os

import matplotlib.pyplot as plt

import input_data
import materials

FOLDER = "results"
BLUE = "#2a78d6"
GREY = "#52514e"
CONCRETE = "#e4e2dc"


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


def finish_section(picture, title, file_name):
    """Set the limits, add the titles and save the picture."""
    space = 0.12 * max(input_data.WIDTH, input_data.HEIGHT)
    picture.set_xlim(-input_data.WIDTH / 2 - space, input_data.WIDTH / 2 + space)
    picture.set_ylim(-input_data.HEIGHT / 2 - space, input_data.HEIGHT / 2 + space)
    picture.set_aspect("equal")            # 1 mm is the same in x and in y
    picture.set_title(title)
    picture.set_xlabel("x (mm)")
    picture.set_ylabel("y (mm)")
    os.makedirs(FOLDER, exist_ok=True)
    plt.savefig(os.path.join(FOLDER, file_name), dpi=150, bbox_inches="tight")
    plt.close()


def plot_section(bars):
    """Draw the section with the stirrup and the bar numbers."""
    plt.figure(figsize=(7, 8))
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
                   f"{len(bars)} bars", "section.png")


def plot_pieces(bars):
    """Draw the lines where the concrete is cut into small pieces."""
    plt.figure(figsize=(7, 8))
    picture = draw_concrete_and_bars(bars)
    width = input_data.WIDTH
    height = input_data.HEIGHT
    for i in range(input_data.PIECES_X + 1):
        x = -width / 2 + i * width / input_data.PIECES_X
        plt.plot([x, x], [-height / 2, height / 2], color=GREY, linewidth=0.4)
    for j in range(input_data.PIECES_Y + 1):
        y = -height / 2 + j * height / input_data.PIECES_Y
        plt.plot([-width / 2, width / 2], [y, y], color=GREY, linewidth=0.4)
    finish_section(picture, f"Concrete cut into {input_data.PIECES_X} x "
                   f"{input_data.PIECES_Y} pieces", "pieces.png")
