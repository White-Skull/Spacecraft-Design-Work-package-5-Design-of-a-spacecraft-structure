import math

# ============================================================
# WP5 - SECTION 5.3: LAUNCH LOADS AND SHELL BUCKLING
# 1. INPUTS (fill in None values, using SI units)
# ============================================================
R = 0.265                    # Inner radius [m]
L = None                    # Cylinder length [m]
m_sc_initial = 1039.51         # Initial spacecraft mass [kg]
m_shell_in_initial = None  # Old shell mass included in spacecraft mass [kg]
m_caps_in_initial = None   # Old cap mass included in spacecraft mass [kg]
m_system_in_initial = None # Old pressurisation mass included in total [kg]

g = 9.81                    # Gravitational acceleration [m/s^2]
n_z = None                  # Axial launch load factor [g]
SF_buckling = None          # Buckling safety factor [-]
SF_yield = None             # Yield safety factor [-]

t_min = None                # Minimum allowed thickness [m]
t_max = None                # Maximum allowed thickness [m]
t_tol = 1e-9                # Thickness convergence tolerance [m]
p_cases = [0, 5e5]          # Pressure difference [Pa]

# Enter 0 for a mass that is not present in the relevant design.
materials = {
    "Al 2219-T851": {
        "E": 72.4,          # Young's modulus [Pa]
        "nu": 0.33,         # Poisson's ratio [-]
        "Fty": 352,        # Tensile yield strength [Pa]
        "Fcy": 352,        # Compressive yield strength [Pa]
        "rho": 2840,        # Density [kg/m^3]
        "t_initial": 0.000565,  # Initial thickness from 5.2 [m]
        "m_caps": 0.71,     # Total mass of both sized pressure caps [kg]
        "m_system": None,   # Extra pressurisation hardware [kg]
    },
    "Ti-6Al-4V": {
        "E": 113.8,
        "nu": 0.34,
        "Fty": 880,
        "Fcy": 880,
        "rho": 4430,
        "t_initial": 0.000226,
        "m_caps": 0.44,
        "m_system": None,
    }
}

# ============================================================
# 2. CALCULATE STRESSES AND MARGINS OF SAFETY
# ============================================================
def calculate(t, p, mat):
    E = mat["E"]
    nu = mat["nu"]
    Fty = mat["Fty"]
    Fcy = mat["Fcy"]
    rho = mat["rho"]

    # Cross-sectional properties
    A = math.pi * ((R + t)**2 - R**2)
    I = math.pi / 4 * ((R + t)**4 - R**4)

    # Update spacecraft mass; remove old design before adding new design.
    m_shell = rho * A * L
    if p > 0:
        m_caps = mat["m_caps"]
        m_system = mat["m_system"]
    else:
        m_caps = 0
        m_system = 0

    m_structure = m_shell + m_caps + m_system
    m_sc = (m_sc_initial - m_shell_in_initial - m_caps_in_initial
            - m_system_in_initial + m_structure)

    # Launch load and unfactored axial compressive stress
    F_launch = m_sc * n_z * g
    sigma_launch = F_launch / A

    # Euler column buckling (Eq. 4.1, simply supported)
    sigma_euler = math.pi**2 * E * I / (A * L**2)

    # Minimum buckling coefficient (Eq. 4.4, continuous optimum)
    C = 12 * L**4 * (1 - nu**2) / (math.pi**4 * R**2 * t**2)
    lambda_opt = math.sqrt(C)
    k = lambda_opt + C / lambda_opt

    # Pressure parameter (Eq. 4.3) and shell buckling (Eq. 4.2)
    Q = (p / E) * (R / t)**2
    sigma_shell = (1.983 - 0.983 * math.exp(-23.14 * Q)) * k * (
        math.pi**2 * E / (12 * (1 - nu**2))) * (t / L)**2

    # Thin-wall pressure stresses, tension positive, compression negative
    sigma_hoop = p * R / t
    sigma_axial_pressure = p * R / (2 * t)
    sigma_axial_net = sigma_axial_pressure - sigma_launch
    sigma_vm = math.sqrt(sigma_hoop**2 + sigma_axial_net**2
                         - sigma_hoop * sigma_axial_net)

    # Use full launch compression in the buckling checks (conservative).
    MS_Euler = sigma_euler / (SF_buckling * sigma_launch) - 1
    MS_shell = sigma_shell / (SF_buckling * sigma_launch) - 1
    MS_yield = min(Fty, Fcy) / (SF_yield * sigma_vm) - 1

    margins = {
        "Euler buckling": MS_Euler,
        "Shell buckling": MS_shell,
        "Combined yielding": MS_yield
    }
    if p > 0:
        MS_pressure = Fty / (SF_yield * sigma_hoop) - 1
        margins["Pressure-only hoop yielding"] = MS_pressure

    # Store results for the optimisation and output.
    return {
        "t": t,
        "m_shell": m_shell,
        "m_caps": m_caps,
        "m_system": m_system,
        "m_structure": m_structure,
        "m_sc": m_sc,
        "F_launch": F_launch,
        "sigma_launch": sigma_launch,
        "sigma_euler": sigma_euler,
        "sigma_shell": sigma_shell,
        "sigma_hoop": sigma_hoop,
        "sigma_vm": sigma_vm,
        "lambda_opt": lambda_opt,
        "k": k,
        "Q": Q,
        "margins": margins
    }

# ============================================================
# 3. FIND MINIMUM PASSING THICKNESS
# ============================================================
def passes(result):
    # The design passes only if every margin of safety is non-negative.
    return min(result["margins"].values()) >= 0


def optimise(p, mat):
    low = t_min
    high = t_max

    if passes(calculate(low, p, mat)):
        return calculate(low, p, mat)

    if not passes(calculate(high, p, mat)):
        return None

    # Binary search: assumes passing designs remain passing as t increases.
    while high - low > t_tol:
        t = (low + high) / 2
        result = calculate(t, p, mat)

        if passes(result):
            high = t       # Try a thinner shell.
        else:
            low = t        # A thicker shell is needed.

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
