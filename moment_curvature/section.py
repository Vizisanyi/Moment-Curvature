# =====================================================================
# section.py  -  THE SECTION BUILDER
#
# It reads the sizes from input_data.py and makes two lists:
#     bars    each bar is            (x, y, diameter)
#     mesh    each element is        (x, y, area)
#
# Lengths are in mm.  The origin (0, 0) is the centre of the section,
# x goes to the right and y goes up.
# =====================================================================
import math

import input_data

TINY = 1e-6        # protects us from very small rounding errors


# ------------------------ PLACING THE BARS ------------------------

def make_bars():
    """Return the list of all the bars in the section."""
    if input_data.BAR_LAYOUT == "custom":
        return list(input_data.CUSTOM_BARS)

    bars = []
    bars += make_row(input_data.BARS_BOTTOM, input_data.DIAMETER_BOTTOM, "bottom")
    bars += make_row(input_data.BARS_TOP, input_data.DIAMETER_TOP, "top")
    bars += make_side(input_data.BARS_LEFT, input_data.DIAMETER_LEFT, "left")
    bars += make_side(input_data.BARS_RIGHT, input_data.DIAMETER_RIGHT, "right")
    return bars


def edge_distance(diameter):
    """Distance from the concrete face to the centre of a bar."""
    return input_data.COVER + input_data.STIRRUP_DIAMETER + diameter / 2


def make_row(number, diameter, place):
    """Make the bottom row or the top row, with equal gaps."""
    y = input_data.HEIGHT / 2 - edge_distance(diameter)
    if place == "bottom":
        y = -y

    if number == 1:
        return [(0, y, diameter)]          # one bar goes in the middle

    x_last = input_data.WIDTH / 2 - edge_distance(diameter)
    x_first = -x_last
    row = []
    for i in range(number):
        x = x_first + i * (x_last - x_first) / (number - 1)
        row.append((x, y, diameter))
    return row


def make_side(number, diameter, place):
    """Make the bars on one side, between the bottom and the top row."""
    x = input_data.WIDTH / 2 - edge_distance(diameter)
    if place == "left":
        x = -x

    y_bottom = -input_data.HEIGHT / 2 + edge_distance(input_data.DIAMETER_BOTTOM)
    y_top = input_data.HEIGHT / 2 - edge_distance(input_data.DIAMETER_TOP)
    gap = (y_top - y_bottom) / (number + 1)
    side = []
    for i in range(1, number + 1):
        side.append((x, y_bottom + i * gap, diameter))
    return side


# ---------------------- MESHING THE CONCRETE ----------------------

def make_mesh():
    """Divide the concrete into small rectangles, called elements."""
    dx = input_data.WIDTH / input_data.ELEMENTS_X    # width of one element
    dy = input_data.HEIGHT / input_data.ELEMENTS_Y   # height of one element
    mesh = []
    for i in range(input_data.ELEMENTS_X):
        for j in range(input_data.ELEMENTS_Y):
            x = -input_data.WIDTH / 2 + (i + 0.5) * dx
            y = -input_data.HEIGHT / 2 + (j + 0.5) * dy
            mesh.append((x, y, dx * dy))
    return mesh


# ----------------------------- AREAS ------------------------------

def concrete_area():
    """Area of the whole rectangle, in mm2."""
    return input_data.WIDTH * input_data.HEIGHT


def bar_area(diameter):
    """Area of one bar, in mm2."""
    return math.pi * diameter ** 2 / 4


def steel_area(bars):
    """Area of all the bars together, in mm2."""
    total = 0
    for x, y, diameter in bars:
        total = total + bar_area(diameter)
    return total


# ----------------------------- CHECKS -----------------------------

def check_input():
    """Stop with a clear message if a number in input_data.py is wrong."""
    if input_data.WIDTH <= 0 or input_data.HEIGHT <= 0:
        raise ValueError("WIDTH and HEIGHT must be bigger than 0")
    if input_data.COVER < 0 or input_data.STIRRUP_DIAMETER < 0:
        raise ValueError("COVER and STIRRUP_DIAMETER cannot be negative")
    if 2 * (input_data.COVER + input_data.STIRRUP_DIAMETER) >= min(input_data.WIDTH,
                                                                 input_data.HEIGHT):
        raise ValueError("COVER is too big for this section")
    if input_data.BAR_LAYOUT not in ["automatic", "custom"]:
        raise ValueError('BAR_LAYOUT must be "automatic" or "custom"')
    for number in [input_data.BARS_BOTTOM, input_data.BARS_TOP,
                   input_data.BARS_LEFT, input_data.BARS_RIGHT]:
        if number < 0 or number != int(number):
            raise ValueError("The number of bars must be 0, 1, 2, 3 ...")
    for number in [input_data.ELEMENTS_X, input_data.ELEMENTS_Y]:
        if number < 1 or number != int(number):
            raise ValueError("ELEMENTS_X and ELEMENTS_Y must be 1, 2, 3 ...")


def face_distance(bar):
    """Smallest concrete thickness between a bar and the concrete face."""
    x, y, diameter = bar
    distance_x = input_data.WIDTH / 2 - abs(x) - diameter / 2
    distance_y = input_data.HEIGHT / 2 - abs(y) - diameter / 2
    return min(distance_x, distance_y)


def clear_distance(bar_1, bar_2):
    """Free space between two bars. Negative means that they overlap."""
    x1, y1, diameter_1 = bar_1
    x2, y2, diameter_2 = bar_2
    centre_to_centre = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    return centre_to_centre - diameter_1 / 2 - diameter_2 / 2


def check_bars(bars):
    """Stop if the bars are impossible (outside, or one over another)."""
    if len(bars) == 0:
        raise ValueError("The section has no bars")
    for i in range(len(bars)):
        if bars[i][2] <= 0:
            raise ValueError(f"Bar {i + 1} must have a diameter bigger than 0")
        if face_distance(bars[i]) < -TINY:
            raise ValueError(f"Bar {i + 1} is outside the concrete")
        for j in range(i + 1, len(bars)):
            if clear_distance(bars[i], bars[j]) < -TINY:
                raise ValueError(f"Bars {i + 1} and {j + 1} overlap")


def find_warnings(bars):
    """Return a list of messages where a Eurocode 2 rule is not respected.
    The program still works, but you should look at your section."""
    warnings = []

    # Cover: the stirrup must also fit between the bar and the face
    needed = input_data.COVER + input_data.STIRRUP_DIAMETER
    for i in range(len(bars)):
        if face_distance(bars[i]) < needed - TINY:
            warnings.append(f"Bar {i + 1}: only {face_distance(bars[i]):.0f} mm to the "
                            f"concrete face, cover + stirrup need {needed:.0f} mm")

    # Free space between the bars, 8.2(2)
    for i in range(len(bars)):
        for j in range(i + 1, len(bars)):
            space = clear_distance(bars[i], bars[j])
            needed = max(bars[i][2], bars[j][2], input_data.AGGREGATE_SIZE + 5, 20)
            if space < needed - TINY:
                warnings.append(f"Bars {i + 1} and {j + 1}: only {space:.0f} mm free "
                                f"between them, 8.2(2) needs {needed:.0f} mm")

    # Amount of steel in a column, 9.5.2(2) and 9.5.2(3)
    ratio = steel_area(bars) / concrete_area()
    if ratio < 0.002:
        warnings.append(f"Steel is {ratio * 100:.2f} % of the concrete, "
                        "less than 0.2 % (columns, 9.5.2(2))")
    if ratio > 0.04:
        warnings.append(f"Steel is {ratio * 100:.2f} % of the concrete, "
                        "more than 4 % (columns, 9.5.2(3))")
    return warnings
