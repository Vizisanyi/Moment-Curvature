# =====================================================================
# main.py  -  RUN THIS FILE
# =====================================================================
import forces
import input_data
import materials
import plots
import section

materials.check_input()
section.check_input()
values = input_data.VALUES

# ----- Print the important numbers of each material -----
print(f"Values used: {values}")
print()
print("CONCRETE")
print(f"  strength                 {materials.concrete_strength(values):8.2f} MPa")
print(f"  flat part begins at      {materials.concrete_strain_c3():8.5f}")
print(f"  crushes at               {materials.concrete_strain_cu3():8.5f}")
print()
print("STEEL")
print(f"  yield strength           {materials.steel_strength(values):8.2f} MPa")
print(f"  yields at                {materials.steel_yield_strain(values):8.5f}")
if input_data.STEEL_BRANCH == "inclined":
    print(f"  strain limit             {materials.steel_strain_limit(values):8.5f}")

# ----- Print the stress for every strain in the test list -----
print()
print("   strain    concrete (MPa)    steel (MPa)")
for strain in input_data.TEST_STRAINS:
    concrete = materials.concrete_stress(strain, values)
    steel = materials.steel_stress(strain, values)
    print(f"{strain:9.5f} {concrete:17.2f} {steel:14.2f}")

# ----- Build the section -----
bars = section.make_bars()
section.check_bars(bars)
mesh = section.make_mesh()
concrete_area = section.concrete_area()
steel_area = section.steel_area(bars)

print()
print("SECTION")
print(f"  width x height           {input_data.WIDTH} x {input_data.HEIGHT} mm")
print(f"  concrete area            {concrete_area:8.0f} mm2")
print(f"  steel area               {steel_area:8.0f} mm2")
print(f"  steel / concrete         {steel_area / concrete_area * 100:8.2f} %")
print(f"  mesh elements            {len(mesh):8d}")

print()
print("   bar    x (mm)    y (mm)    diameter (mm)")
for i in range(len(bars)):
    x, y, diameter = bars[i]
    print(f"{i + 1:6d} {x:9.1f} {y:9.1f} {diameter:16.0f}")

print()
warnings = section.find_warnings(bars)
if len(warnings) == 0:
    print("Section checks: OK")
for warning in warnings:
    print("WARNING: " + warning)

# ----- Find the strain for the applied axial force -----
forces.check_input(bars, values)
strain = forces.find_strain(input_data.APPLIED_N, bars, values)
concrete = materials.concrete_stress(strain, values)
steel = materials.steel_stress(strain, values)
concrete_force = concrete * (concrete_area - steel_area) / 1000
steel_force = steel * steel_area / 1000

print()
print("AXIAL FORCE N (no bending yet)")
print(f"  applied N                {input_data.APPLIED_N:8.1f} kN")
print(f"  strain found             {strain:8.6f}")
print(f"  concrete stress          {concrete:8.2f} MPa")
print(f"  steel stress             {steel:8.2f} MPa")
print(f"  force in the concrete    {concrete_force:8.1f} kN")
print(f"  force in the steel       {steel_force:8.1f} kN")
print(f"  both together            {concrete_force + steel_force:8.1f} kN")
print(f"  biggest compression      {forces.biggest_compression(bars, values):8.1f} kN")
print(f"  biggest tension          {forces.biggest_tension(bars, values):8.1f} kN")
for warning in forces.find_warnings(bars):
    print("WARNING: " + warning)

# ----- Draw the diagrams -----
plots.plot_concrete()
plots.plot_steel()
plots.plot_section(bars)
plots.plot_mesh(bars)
plots.plot_axial_force(bars, strain)
element_stresses = forces.element_stresses(strain, mesh, values)
bar_stresses = forces.bar_stresses(strain, bars, values)
plots.plot_stress_map(bars, element_stresses, bar_stresses)
print()
print("Done. The diagrams are open in 6 windows. Close them to end the program.")
plots.show_windows()
