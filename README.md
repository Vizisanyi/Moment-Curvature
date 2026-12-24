# Moment-Curvature
Python tool for nonlinear moment-curvature analysis of rectangular reinforced concrete sections under axial force and biaxial bending (Eurocode 2).


## What works now

Part 1, the materials: you give a strain and the program returns the stress in the concrete and in the steel. It also draws both stress-strain diagrams.

Part 2, the section builder: you give the width, height, cover and bars. The program places the bars, divides the concrete into a mesh of small elements, checks the section and draws it.

Part 3, the axial force: you give N, and the program finds the strain, the stresses and the biggest N the section can carry. You can also write Mx and My, but they are not used yet.

Part 4, the stress map: a window shows the section with every concrete element and every bar coloured by its stress, for your N.

The bending and the moment-curvature diagram are not included yet.

## How to run it

1. Install Python 3 from [python.org](https://www.python.org).
2. Open a terminal in the folder `moment_curvature`.
3. Install the drawing library (only once): `pip install matplotlib`
4. Start the program: `python main.py`

The diagrams open in windows, where you can zoom and move around. The program ends when you close them. It does not save any picture files.

## The files

| File | What it does |
|---|---|
| `moment_curvature/input_data.py` | The numbers you can change |
| `moment_curvature/main.py` | The file you run |
| `moment_curvature/materials.py` | The concrete and steel rules |
| `moment_curvature/section.py` | Places the bars and makes the concrete mesh |
| `moment_curvature/forces.py` | Calculates the axial force N and finds its strain and the stresses |
| `moment_curvature/plots.py` | Draws the diagrams |
| `moment_curvature/check_by_hand.py` | Compares the program with hand calculations |
| `docs/Explanation_part_1_materials.pdf` | Explains the materials in simple words |
| `docs/Explanation_part_2_section.pdf` | Explains the section builder in simple words |
| `docs/Explanation_part_3_axial_force.pdf` | Explains the axial force in simple words |
| `docs/Explanation_part_4_stress_map.pdf` | Explains the stress map in simple words |
