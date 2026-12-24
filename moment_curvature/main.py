# =====================================================================
# main.py  -  RUN THIS FILE
# =====================================================================
import input_data
import materials
import plots

materials.check_input()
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

# ----- Draw the diagrams -----
plots.plot_concrete()
plots.plot_steel()
print()
print("Done. The pictures are in the folder 'results'.")
