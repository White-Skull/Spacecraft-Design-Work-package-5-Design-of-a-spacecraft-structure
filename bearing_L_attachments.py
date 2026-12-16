import numpy as np
from test import computeLugForce

# panels configuration
n_sides = 4
n_transverse = 3
a = 9.80665 * np.array([[1.8], [1.8], [6.0]])

# mass of the sandwich panels
mass_closing = 4.49827695  # kg
mass_side = 5.622846188  # kg
mass_transverse = 4.023293002  # kg

# mass of all internal components in each floor
mass_components_0 = 109.2192 # kg
mass_components_1 = 29.7898 # kg
mass_components_2 = 0 # kg

# mass computation for each floor
mass_0 = mass_side * n_sides/n_transverse + mass_components_0 + mass_closing
mass_1 = mass_side * n_sides/n_transverse + mass_components_1 + mass_transverse     
mass_2 = mass_closing

# forces on fasteners of attachments between transverse panels and main cylindrical shell PER FASTENER
mass_connection = mass_side * n_sides / n_transverse
force_per_connection_fastener = computeLugForce(mass_connection, a, 8, 3)

force_per_fastener_closing_transverse = []

# forces on fasteners of attachments between closing and transverse panels
for i in range(n_transverse):
    force_per_fastener = computeLugForce(eval(f"mass_{i}"), a, 8, 2)
    force_per_fastener_closing_transverse.append(force_per_fastener.flatten())

force_per_fastener_closing_transverse_array = np.array(
    force_per_fastener_closing_transverse
)

# pitch limits as given in the reader (based on the material of the plate)
PITCH_LIMITS = {  # (min, max) in multiples of D (= diameter)
    "metal": (2.0, 3.0),
    "composite": (4.0, 5.0),
}


class Bearing:
    def __init__(
        self,
        diameter,
        sigma_br,
        material="metal",
        safety_factor=1.5,
    ):

        material = material.lower()
        if material not in PITCH_LIMITS:
            raise ValueError(f"Material must be one of {list(PITCH_LIMITS)}")
        self.material = material

        # assuming all fasteners will have the same diameter we only neeed to store one value here
        self.diameter = diameter

        # Define the safety factor and the bearing stress
        self.sigma_plate, self.sf = sigma_br, safety_factor

    # Now we will assume symmetry and thus cg will always lie in the middle between the fasteners. So My will be zero
    def get_bearing_forces_closing_transverse(self):
        F = force_per_fastener_closing_transverse_array      

        self.vertical_loads_ct = np.hypot(F[:, 0], F[:, 2])    
        self.horizontal_loads_ct = np.hypot(F[:, 0], F[:, 1])  

        denom = self.diameter * self.sigma_plate
        self.thicknesses_vertical_plate_ct = self.vertical_loads_ct / denom
        self.thicknesses_horizontal_plate_ct = self.horizontal_loads_ct / denom

    def get_bearing_forces_shell_transverse(self):
        F = force_per_connection_fastener.flatten()          

        self.vertical_load_st = np.hypot(F[0], F[2])
        self.horizontal_load_st = np.hypot(F[0], F[1])

        denom = self.diameter * self.sigma_plate
        self.t_v_plate_st = self.vertical_load_st / denom
        self.t_h_plate_st = self.horizontal_load_st / denom

    def report_initial_thicknesses(self):
        '''Here we report the initial thicknesses of the back-up plates of the L attachments before the iterations begin.
        We also include a safety factor of 1.15 (15%). '''

        thicknesses_vertical_plate_closing_transverse = 1.15 * np.array(self.thicknesses_vertical_plate_ct)
        thicknesses_horizontal_plate_closing_transverse = 1.15 * np.array(self.thicknesses_horizontal_plate_ct)
        thickness_vertical_plate_shell_transverse = 1.15 * np.array(self.t_v_plate_st)
        thicknesses_horizontal_plate_shell_transverse = 1.15 * np.array(self.t_h_plate_st)

        return thicknesses_vertical_plate_closing_transverse, thicknesses_horizontal_plate_closing_transverse, thickness_vertical_plate_shell_transverse, thicknesses_horizontal_plate_shell_transverse
    
    def wall_bearing_check(self, sigma_allow_wall, sigma_allow_shell):
        '''We hereby write a code to ensure the shell and the panels (closing and transverse do not fail)'''
        pass
        

   
b = Bearing(0.004, 352e6)

b = Bearing(0.004, 352e6)
b.get_bearing_forces_closing_transverse()
b.get_bearing_forces_shell_transverse()
results = b.report_initial_thicknesses()

for t in results:
    print(t * 1000, "mm")
