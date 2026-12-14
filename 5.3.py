import numpy as np

# 1. INPUT PARAMETERS

# Spacecraft properties
m_sc = 1214.15          # Spacecraft mass [kg]
g = 9.81                # Gravitational acceleration [m/s^2]
a_z = 6.5 * g          # Axial launch acceleration [m/s^2]
SF = 1.5               # Safety factor [-]

# Shell geometry
R = 0.265              # Inner radius [m]
L = 1.345              # Shell length [m]
t1 = 0.000565             # Shell thickness [m]

# Material properties
E_Al = 72.4e9          # Young's modulus aluminium [Pa]
E_Ti = 113.8e9         # Young's modulus titanium [Pa]

# 2. AXIAL COMPRESSIVE LOAD


F_z = m_sc * a_z
F_design = SF * F_z

# 3. CROSS-SECTIONAL PROPERTIES

# Cross-sectional area [m^2]
A = np.pi * ((R + t1)**2 - R**2)

# Second moment of area [m^4]
I = (np.pi / 4) * ((R + t1)**4 - R**4)


# 4. APPLIED COMPRESSIVE STRESS

sigma_applied = F_design / A

# 5. CRITICAL EULER BUCKLING STRESS

# Aluminium
sigma_cr_Al = (np.pi**2 * E_Al * I) / (A * L**2)

# Titanium
sigma_cr_Ti = (np.pi**2 * E_Ti * I) / (A * L**2)

# 6. MARGIN OF SAFETY

MS_Al = sigma_cr_Al / sigma_applied - 1
MS_Ti = sigma_cr_Ti / sigma_applied - 1

# 7. RESULTS

print("EULER COLUMN BUCKLING CHECK")
print("----------------------------")

print(f"Shell thickness: {t1 * 1000:.3f} mm")
print(f"Axial force: {F_z:.2f} N")
print(f"Design force: {F_design:.2f} N")
print(f"Cross-sectional area: {A:.6e} m^2")
print(f"Second moment of area: {I:.6e} m^4")
print(f"Applied stress: {sigma_applied / 1e6:.2f} MPa")

print("\nALUMINIUM 2219-T851")
print(f"Critical stress: {sigma_cr_Al / 1e6:.2f} MPa")
print(f"Margin of safety: {MS_Al:.3f}")

if MS_Al >= 0:
    print("Euler buckling: PASS")
else:
    print("Euler buckling: FAIL")

print("\nTITANIUM Ti-6Al-4V")
print(f"Critical stress: {sigma_cr_Ti / 1e6:.2f} MPa")
print(f"Margin of safety: {MS_Ti:.3f}")

if MS_Ti >= 0:
    print("Euler buckling: PASS")
else:
    print("Euler buckling: FAIL")
