    return calculate(high, p, mat)

# ============================================================
# 4. PRINT RESULTS
# ============================================================
def print_result(result):
    print(f"Thickness: {result['t'] * 1000:.6f} mm")
    print(f"Shell mass: {result['m_shell']:.3f} kg")
    print(f"Cap mass: {result['m_caps']:.3f} kg")
    print(f"Pressurisation mass: {result['m_system']:.3f} kg")
    print(f"Total design mass: {result['m_structure']:.3f} kg")
    print(f"Spacecraft mass: {result['m_sc']:.3f} kg")
    print(f"Launch force: {result['F_launch']:.2f} N")
    print(f"Applied stress: {result['sigma_launch'] / 1e6:.3f} MPa")
    print(f"Euler critical stress: {result['sigma_euler'] / 1e6:.3f} MPa")
    print(f"Shell critical stress: {result['sigma_shell'] / 1e6:.3f} MPa")
    print(f"Hoop stress: {result['sigma_hoop'] / 1e6:.3f} MPa")
    print(f"Von Mises stress: {result['sigma_vm'] / 1e6:.3f} MPa")

    print("\nMargins of safety:")
    for name, MS in result["margins"].items():
        print(f"{name}: {MS:.6f}")

    governing = min(result["margins"], key=result["margins"].get)
    print("Governing check:", governing)

    if passes(result):
        print("Result: PASS")
    else:
        print("Result: FAIL")

# ============================================================
# 5. RUN ALL FOUR DESIGN CASES AND COMPARE THEM
# ============================================================
def run():
    # Basic input validation, kept separate from engineering calculations.
    inputs = [R, L, m_sc_initial, m_shell_in_initial, m_caps_in_initial,
              m_system_in_initial, n_z, SF_buckling, SF_yield, t_min, t_max]
    for mat in materials.values():
        inputs.extend(mat.values())
    if None in inputs:
        raise ValueError("Fill in all None values in Section 1 first.")
    if not (0 < t_min < t_max and R > 0 and L > 0 and n_z > 0
            and SF_buckling >= 1 and SF_yield >= 1
            and min(m_shell_in_initial, m_caps_in_initial, m_system_in_initial) >= 0
            and m_sc_initial > m_shell_in_initial + m_caps_in_initial + m_system_in_initial):
        raise ValueError("Check geometry, mass, thickness and safety factor inputs.")
    for mat in materials.values():
        if not (min(mat["E"], mat["Fty"], mat["Fcy"], mat["rho"], mat["t_initial"]) > 0
                and -1 < mat["nu"] < 0.5 and min(mat["m_caps"], mat["m_system"]) >= 0):
            raise ValueError("Check material properties and masses.")

    best_mass = math.inf
    best_design = None

    for name, mat in materials.items():
        final_results = {}

        for p in p_cases:
            print("\n" + "=" * 50)
            print(name, "-", p / 1e5, "bar")

            print("\nINITIAL DESIGN")
            initial = calculate(mat["t_initial"], p, mat)
            print_result(initial)

            print("\nOPTIMISED DESIGN")
            final = optimise(p, mat)

            if final is None:
                print("No passing thickness within the specified limits.")
            else:
                print_result(final)
                final_results[p] = final

                if final["m_structure"] < best_mass:
                    best_mass = final["m_structure"]
                    best_design = name + " - " + str(p / 1e5) + " bar"

        # Compare pressure effect at the same initial thickness.
        initial_0 = calculate(mat["t_initial"], 0, mat)
        initial_5 = calculate(mat["t_initial"], 5e5, mat)
        improvement = initial_5["sigma_shell"] / initial_0["sigma_shell"]
        print(f"\n{name}: pressure increases critical shell stress by a factor of {improvement:.3f}")

        # Compare optimised total design masses (including pressure caps).
        if 0 in final_results and 5e5 in final_results:
            mass_0 = final_results[0]["m_structure"]
            mass_5 = final_results[5e5]["m_structure"]
            saving = (mass_0 - mass_5) / mass_0 * 100
            print(f"Total mass saving with pressure: {saving:.2f}%")

    print("\n" + "=" * 50)
    if best_design is not None:
        print("Lightest feasible design:", best_design)
        print(f"Total design mass: {best_mass:.3f} kg")
    else:
        print("No feasible design found.")


if __name__ == "__main__":
    run()
