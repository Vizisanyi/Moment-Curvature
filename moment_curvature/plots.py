# =====================================================================
# plots.py  -  DRAWS THE MATERIALS, THE SECTION AND THE FORCE N
# Every diagram gets its own window, where you can zoom and move around.
# Nothing is saved, unless you press the save button in the window.
# =====================================================================
import math

import matplotlib.pyplot as plt

import forces
import input_data
import materials

BLUE = "#2a78d6"
GREY = "#52514e"
CONCRETE = "#e4e2dc"
ORANGE = "#eb6834"
SNAP_DISTANCE = 20     # in pixels: how near the mouse must be to a point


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

def characteristic_points(bars, values):
    """The important points of the diagram. One point is (name, strain, N)."""
    yield_strain = materials.steel_yield_strain(values)
    compression_end = materials.concrete_strain_c3()

    names_and_strains = [
        ("End of tension: steel strain limit", -materials.steel_strain_limit(values)),
        ("Steel yields in tension", -yield_strain),
        ("No force", 0),
    ]
    if yield_strain < compression_end:     # happens only with strong concrete
        names_and_strains.append(("Steel yields in compression", yield_strain))
    names_and_strains.append(("End of compression: concrete at full strength",
                              compression_end))

    points = []
    for name, strain in names_and_strains:
        points.append((name, strain, forces.axial_force(strain, bars, values)))
    return points


def plot_axial_force(bars, strain_found):
    """Draw N for many strains, and a point for your applied N."""
    values = input_data.VALUES
    # From the steel limit in tension (it depends on STEEL_CLASS) to compression
    strains = make_strains(-materials.steel_strain_limit(values),
                           materials.concrete_strain_c3())
    # Add the characteristic strains too, so the corners of the line are exact
    points = characteristic_points(bars, values)
    strains = sorted(strains + [strain for name, strain, N in points])
    axial_forces = [forces.axial_force(strain, bars, values) for strain in strains]
    per_mille = [strain * 1000 for strain in strains]

    plt.figure("Axial force", figsize=(8, 5))
    plt.plot(per_mille, axial_forces, color=BLUE, linewidth=2,
             label=f"N of the section ({values})")
    plt.plot([strain * 1000 for name, strain, N in points],
             [N for name, strain, N in points], "o", color="white",
             markeredgecolor=BLUE, markeredgewidth=2, markersize=8,
             label="characteristic points")
    plt.plot(strain_found * 1000, input_data.APPLIED_N, "o", color="black", markersize=8,
             label=f"your N = {input_data.APPLIED_N} kN")
    finish_diagram("Axial force N, without bending")
    plt.ylabel("N (kN), compression is positive")
    plt.tight_layout()

    # Your N is first in the list, so it wins if two points are equally close
    add_snap([("Your N", strain_found, input_data.APPLIED_N)] + points)


def add_snap(points):
    """When the mouse comes near a point, jump to it and show its numbers."""
    picture = plt.gca()
    window = plt.gcf()
    label = picture.annotate("", xy=(0, 0), xytext=(0, 0), textcoords="offset points",
                             fontsize=10, zorder=10,
                             bbox={"facecolor": "white", "edgecolor": GREY},
                             arrowprops={"arrowstyle": "-", "color": GREY})
    ring, = picture.plot([0], [0], "o", markersize=15, markerfacecolor="none",
                         markeredgecolor=ORANGE, markeredgewidth=2, zorder=9)
    label.set_visible(False)
    ring.set_visible(False)

    def mouse_moved(event):
        """Python calls this by itself every time the mouse moves."""
        # 1. Look for the nearest point, not farther than SNAP_DISTANCE
        nearest = None
        smallest_distance = SNAP_DISTANCE
        if event.inaxes == picture:
            for point in points:
                name, strain, N = point
                # Where is this point on the screen, in pixels?
                screen_x, screen_y = picture.transData.transform((strain * 1000, N))
                distance = math.hypot(screen_x - event.x, screen_y - event.y)
                if distance < smallest_distance:
                    smallest_distance = distance
                    nearest = point

        # 2. Show its numbers, or hide them if no point is near
        if nearest is None:
            label.set_visible(False)
            ring.set_visible(False)
        else:
            name, strain, N = nearest
            ring.set_data([strain * 1000], [N])
            label.xy = (strain * 1000, N)
            label.set_text(f"{name}\nstrain = {strain * 1000:.3f} ‰\nN = {N:.1f} kN")
            place_label(label, picture, event)
            label.set_visible(True)
            ring.set_visible(True)
        window.canvas.draw_idle()          # draw the window again

    window.canvas.mpl_connect("motion_notify_event", mouse_moved)


def place_label(label, picture, event):
    """Put the text on the side where there is more space."""
    middle_x = (picture.bbox.x0 + picture.bbox.x1) / 2
    middle_y = (picture.bbox.y0 + picture.bbox.y1) / 2
    if event.x > middle_x:
        x = -25
        label.set_horizontalalignment("right")
    else:
        x = 25
        label.set_horizontalalignment("left")
    if event.y > middle_y:
        y = -25
        label.set_verticalalignment("top")
    else:
        y = 25
        label.set_verticalalignment("bottom")
    label.set_position((x, y))


# ------------------------- THE WINDOWS --------------------------

def show_windows():
    """Open all the windows. The program waits here until you close them."""
    plt.show()
