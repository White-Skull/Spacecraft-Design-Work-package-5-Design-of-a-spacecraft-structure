import numpy as np
from test import computeLugForce

#we first start with reporting the necessary values from the test file (Fastener_Load_Analysis File) 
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

# forces on fasteners of attachments between transverse panels and closing panels
mass_connection = mass_side / n_transverse
force_per_fastener_closing_transverse = computeLugForce(mass_connection, a, 3, 2)

force_per_fastener_shell_transverse = []

# forces on fasteners of attachments between the shell and transverse panels
for i in range(n_transverse):
    force_per_fastener = computeLugForce(eval(f"mass_{i}"), a, 8, 2)
    force_per_fastener_shell_transverse.append(force_per_fastener.flatten())

force_per_fastener_shell_transverse_array = np.array(
    force_per_fastener_shell_transverse
)

# pitch limits as given in the reader (based on the material of the plate)
PITCH_LIMITS = {  # (min, max) in multiples of D (= diameter)
    "metal": (2.0, 3.0),
    "composite": (4.0, 5.0),
}


class Attachment_Bearing:
    def __init__(
        self,
        diameter,
        sigma_attachment_plate,
        sigma_panel, 
        sigma_shell,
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
        self.sigma_plate, self.sf = sigma_attachment_plate, safety_factor
        self.sigma_panel, self.sigma_shell = sigma_panel, sigma_shell

    # Now we will assume symmetry and thus cg will always lie in the middle between the fasteners. So My will be zero
    def get_bearing_forces_shell_transverse(self):
        F = force_per_fastener_shell_transverse_array      

        #note the values here will be per floor (the same applies for the thicknesses)
        self.vertical_plate_loads_st = np.hypot(F[:, 0], F[:, 2])    
        self.horizontal_plate_loads_st = np.hypot(F[:, 0], F[:, 1])  

        denom = self.diameter * self.sigma_plate
        self.thicknesses_vertical_plate_st = self.vertical_plate_loads_st / denom
        self.thicknesses_horizontal_plate_st = self.horizontal_plate_loads_st / denom

        #now assume the vertical plate will be attached to the shell and the horizontal one will be attached on the transverse panel
        self.thickness_shell = np.max(self.vertical_plate_loads_st/(self.diameter*self.sigma_shell))
        self.thickness_transverse_panel_1 = np.max(self.horizontal_plate_loads_st/(self.diameter*self.sigma_panel))

    def get_bearing_forces_closing_transverse(self):
        F = force_per_fastener_closing_transverse.flatten()   #make it a 1D array        

        self.vertical_load_closing_transverse = np.hypot(F[0], F[2])
        self.horizontal_load_closing_transverse = np.hypot(F[0], F[1])

        denom = self.diameter * self.sigma_plate
        self.t_v_plate_ct = self.vertical_load_closing_transverse / denom
        self.t_h_plate_ct = self.horizontal_load_closing_transverse / denom

        #again assume the vertical plate will be attached to the closing panel and the horizontal one will be attached to the transverse panel
        self.thickness_closing_panel = self.vertical_load_closing_transverse/(self.diameter*self.sigma_panel)
        self.thickness_transverse_panel_2 = self.horizontal_load_closing_transverse/(self.diameter*self.sigma_panel)
                
    def report_initial_thicknesses(self):
        '''Here we report the initial thicknesses of the back-up plates of the L attachments before the iterations begin.
        We also include a safety factor of 1.5 (50%). '''

        thicknesses_vertical_plate_shell_transverse = 1.5 * np.array(self.thicknesses_vertical_plate_st)
        thicknesses_horizontal_plate_shell_transverse = 1.5 * np.array(self.thicknesses_horizontal_plate_st)
        thickness_vertical_plate_closing_transverse = 1.5 * np.array(self.t_v_plate_ct)
        thickness_horizontal_plate_closing_transverse = 1.5 * np.array(self.t_h_plate_ct)
        thickness_shell = 1.5 * self.thickness_shell
        thickness_closing_panel = 1.5 * self.thickness_closing_panel
        thickness_transverse_panel = 1.5 * max(self.thickness_transverse_panel_1, self.thickness_transverse_panel_2)
        
        return thicknesses_vertical_plate_shell_transverse, thicknesses_horizontal_plate_shell_transverse, thickness_vertical_plate_closing_transverse, thickness_horizontal_plate_closing_transverse, thickness_shell, thickness_closing_panel, thickness_transverse_panel
    
     
b = Attachment_Bearing(0.004, 503e6, 450e6, 352e6)
b.get_bearing_forces_shell_transverse()
b.get_bearing_forces_closing_transverse()
results = b.report_initial_thicknesses()

(t_v_st, t_h_st, t_v_ct, t_h_ct,
 t_shell, t_closing_panel, t_transverse_panel) = results

#CLAUDE WAS USED HERE FOR MAKING THE PRINTS CLEARER TO THE EYE
print("\nMINIMUM REQUIRED THICKNESSES (bearing, incl. 1.5 safety factor)")

print("\nL-attachment: main shell <-> transverse panel")
print(f"{'Floor':<8}{'Vertical plate [mm]':>22}{'Horizontal plate [mm]':>25}")
for floor, (t_v, t_h) in enumerate(zip(t_v_st, t_h_st)):
    print(f"{floor:<8}{t_v * 1000:>22.3f}{t_h * 1000:>25.3f}")

print("\nL-attachment: closing panel <-> transverse panel")
print(f"  Vertical plate:    {t_v_ct * 1000:.3f} mm")
print(f"  Horizontal plate:  {t_h_ct * 1000:.3f} mm")

print("\nConnected structure")
print(f"  Main shell:        {t_shell * 1000:.3f} mm")
print(f"  Closing panel:     {t_closing_panel * 1000:.3f} mm")
print(f"  Transverse panel:  {t_transverse_panel * 1000:.3f} mm")
