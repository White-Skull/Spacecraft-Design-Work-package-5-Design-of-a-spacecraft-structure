import numpy as np

# 1. INPUT PARAMETERS

# Spacecraft properties
m_sc = 1214.15         # Spacecraft mass [kg]
g = 9.81              # Gravitational acceleration [m/s^2]
a_z = 6.5 * g         # Axial launch acceleration [m/s^2]
SF = 1.5              # Safety factor [-]

# Shell geometry
R = 0.275             # Inner radius [m]
L = 1.345             # Shell length [m]
t1 = 0.000646
t2 = 0.000515            # Shell thickness [m]

# Material properties
E_Al = 72.4e9         # Young's modulus aluminium [Pa]
E_Ti = 113.8e9        # Young's modulus titanium [Pa]

nu_Al = 0.33          # Poisson's ratio aluminium [-]
nu_Ti = 0.34          # Poisson's ratio titanium [-]

# Internal pressure
p_0 = 0               # Unpressurised [Pa]
p_5 = 500000          # Pressurised [Pa]


# 2. AXIAL COMPRESSIVE LOAD

F_z = m_sc * a_z
F_design = SF * F_z


# 3. CROSS-SECTIONAL AREA

A_Al = np.pi * ((R + t1)**2 - R**2)
A_Ti = np.pi * ((R + t2)**2 - R**2)



# 4. APPLIED COMPRESSIVE STRESS

sigma_applied_Al = F_design / A_Al
sigma_applied_Ti = F_design / A_Ti


# 5. BUCKLING COEFFICIENT (Equation 4.4)

# Aluminium
C_Al = (12 * L**4 * (1 - nu_Al**2)) / (np.pi**4 * R**2 * t1**2)

lambda_Al = np.sqrt(C_Al)

k_Al = lambda_Al + C_Al / lambda_Al

# Titanium
C_Ti = (12 * L**4 * (1 - nu_Ti**2)) / (np.pi**4 * R**2 * t2**2)

lambda_Ti = np.sqrt(C_Ti)

k_Ti = lambda_Ti + C_Ti / lambda_Ti


# 6. PRESSURE PARAMETER (Equation 4.3)

# Aluminium
Q_Al_0 = (p_0 / E_Al) * (R / t1)**2
Q_Al_5 = (p_5 / E_Al) * (R / t1)**2

# Titanium
Q_Ti_0 = (p_0 / E_Ti) * (R / t2)**2
Q_Ti_5 = (p_5 / E_Ti) * (R / t2)**2


# 7. CRITICAL SHELL BUCKLING STRESS (Equation 4.2)

# Aluminium - 0 bar
sigma_cr_Al_0 = (
    (1.983 - 0.983 * np.exp(-23.14 * Q_Al_0))
    * k_Al
    * (np.pi**2 * E_Al / (12 * (1 - nu_Al**2)))
    * (t1 / L)**2
)

# Aluminium - 5 bar
sigma_cr_Al_5 = (
    (1.983 - 0.983 * np.exp(-23.14 * Q_Al_5))
    * k_Al
    * (np.pi**2 * E_Al / (12 * (1 - nu_Al**2)))
    * (t1 / L)**2
)

# Titanium - 0 bar
sigma_cr_Ti_0 = (
    (1.983 - 0.983 * np.exp(-23.14 * Q_Ti_0))
    * k_Ti
    * (np.pi**2 * E_Ti / (12 * (1 - nu_Ti**2)))
    * (t2 / L)**2
)

# Titanium - 5 bar
sigma_cr_Ti_5 = (
    (1.983 - 0.983 * np.exp(-23.14 * Q_Ti_5))
    * k_Ti
    * (np.pi**2 * E_Ti / (12 * (1 - nu_Ti**2)))
    * (t2 / L)**2
)


# 8. MARGINS OF SAFETY

MS_Al_0 = sigma_cr_Al_0 / sigma_applied_Al - 1
MS_Al_5 = sigma_cr_Al_5 / sigma_applied_Al - 1

MS_Ti_0 = sigma_cr_Ti_0 / sigma_applied_Ti - 1
MS_Ti_5 = sigma_cr_Ti_5 / sigma_applied_Ti - 1


# 9. RESULTS

print("LOCAL SHELL BUCKLING CHECK")
print("----------------------------")

print(f"Shell thickness Al: {t1 * 1000:.3f} mm")
print(f"Shell thickness Ti: {t2 * 1000:.3f} mm")
print(f"Axial force: {F_z:.2f} N")
print(f"Design force: {F_design:.2f} N")
print(f"Applied stress Al: {sigma_applied_Al / 1e6:.2f} MPa")
print(f"Applied stress Ti: {sigma_applied_Ti / 1e6:.2f} MPa")

print("\nALUMINIUM 2219-T851")

print(f"Optimum lambda: {lambda_Al:.3f}")
print(f"Buckling coefficient: {k_Al:.3f}")

print("\n0 bar")
print(f"Critical stress: {sigma_cr_Al_0 / 1e6:.2f} MPa")
print(f"Margin of safety: {MS_Al_0:.3f}")

if MS_Al_0 >= 0:
    print("Shell buckling: PASS")
else:
    print("Shell buckling: FAIL")

print("\n5 bar")
print(f"Critical stress: {sigma_cr_Al_5 / 1e6:.2f} MPa")
print(f"Margin of safety: {MS_Al_5:.3f}")

if MS_Al_5 >= 0:
    print("Shell buckling: PASS")
else:
    print("Shell buckling: FAIL")


print("\nTITANIUM Ti-6Al-4V")

print(f"Optimum lambda: {lambda_Ti:.3f}")
print(f"Buckling coefficient: {k_Ti:.3f}")

print("\n0 bar")
print(f"Critical stress: {sigma_cr_Ti_0 / 1e6:.2f} MPa")
print(f"Margin of safety: {MS_Ti_0:.3f}")

if MS_Ti_0 >= 0:
    print("Shell buckling: PASS")
else:
    print("Shell buckling: FAIL")

print("\n5 bar")
print(f"Critical stress: {sigma_cr_Ti_5 / 1e6:.2f} MPa")
print(f"Margin of safety: {MS_Ti_5:.3f}")

if MS_Ti_5 >= 0:
    print("Shell buckling: PASS")
else:
    print("Shell buckling: FAIL")


# 10. EFFECT OF INTERNAL PRESSURE

increase_Al = (sigma_cr_Al_5 / sigma_cr_Al_0 - 1) * 100
increase_Ti = (sigma_cr_Ti_5 / sigma_cr_Ti_0 - 1) * 100

print("\nSTABILISING EFFECT OF INTERNAL PRESSURE")

print(f"Aluminium improvement: {increase_Al:.2f}%")
print(f"Titanium improvement: {increase_Ti:.2f}%")

rho_Al = 2840        
rho_Ti = 4430 
t_cap_Al = 0.282e-3   
t_cap_Ti = 0.113e-3 

m_new_Al = rho_Al * np.pi * ((R + t1)**2 - R**2) * L + rho_Al * (4/3) * np.pi * ((R + t_cap_Al/2)**3 - R**3)
m_new_Ti = rho_Ti * np.pi * ((R + t2)**2 - R**2) * L + rho_Ti * (4/3) * np.pi * ((R + t_cap_Ti/2)**3 - R**3)


print("\nNEW THICKNESS AND MASS")
print(f"Al: t = {t1*1000:.3f} mm, shell mass = {m_new_Al:.3f} kg")
print(f"Ti: t = {t2*1000:.3f} mm, shell mass = {m_new_Ti:.3f} kg")
