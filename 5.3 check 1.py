import numpy as np

# 1. INPUT PARAMETERS

# Spacecraft properties
m_sc = 1214.15          # Spacecraft mass [kg]
g = 9.81                # Gravitational acceleration [m/s^2]
a_z = 6.5 * g          # Axial launch acceleration [m/s^2]
SF = 1.5               # Safety factor [-]

# Shell geometry
R = 0.275              # Inner radius [m]
L = 1.325              # Shell length [m]
t1 = 0.000586             # Shell thickness [m]
t2 = 0.000234 
# Material properties
E_Al = 72.4e9          # Young's modulus aluminium [Pa]
E_Ti = 113.8e9         # Young's modulus titanium [Pa]

# 2. AXIAL COMPRESSIVE LOAD


F_z = m_sc * a_z
F_design = SF * F_z

# 3. CROSS-SECTIONAL PROPERTIES

# Cross-sectional area [m^2]
A_Al = np.pi * ((R + t1)**2 - R**2)
A_Ti = np.pi * ((R + t2)**2 - R**2)
# Second moment of area [m^4]
I_Al = (np.pi / 4) * ((R + t1)**4 - R**4)
I_Ti = (np.pi / 4) * ((R + t2)**4 - R**4)

# 4. APPLIED COMPRESSIVE STRESS

sigma_applied_Al = F_design / A_Al
sigma_applied_Ti = F_design / A_Ti
# 5. CRITICAL EULER BUCKLING STRESS

# Aluminium
sigma_cr_Al = (np.pi**2 * E_Al * I_Al) / (A_Al * L**2)

# Titanium
sigma_cr_Ti = (np.pi**2 * E_Ti * I_Ti) / (A_Ti * L**2)

# 6. MARGIN OF SAFETY

MS_Al = sigma_cr_Al / sigma_applied_Al - 1
MS_Ti = sigma_cr_Ti / sigma_applied_Ti - 1

# 7. RESULTS

print("EULER COLUMN BUCKLING CHECK")
print("----------------------------")

print(f"Shell thickness Al: {t1 * 1000:.3f} mm")
print(f"Shell thickness Ti: {t2 * 1000:.3f} mm")
print(f"Axial force: {F_z:.2f} N")
print(f"Design force: {F_design:.2f} N")
print(f"Applied stress: {sigma_applied_Al / 1e6:.2f} MPa")
print(f"Applied stress: {sigma_applied_Ti / 1e6:.2f} MPa")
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
