import numpy as np
import warnings
from test import computeLugForce


# panels configuration
n_sides = 4
n_transverse = 3
a = 9.80665*np.array([[1.8],[1.8],[6.0]])

# mass of the sandwich panels
mass_closing = 4.49827695 # kg
mass_side = 5.622846188 # kg
mass_transverse = 4.023293002 # kg

# forces on fasteners of attachments between transverse panels and main cylindrical shell PER FASTENER 
mass_connection = mass_side * n_sides/n_transverse
force_per_connection_fastener = computeLugForce(mass_connection, a, 8, 3)

force_per_fastener_closing_transverse = []

# forces on fasteners of attachments between closing and transverse panels
for i in range(n_transverse):
    force_per_fastener = computeLugForce(eval(f'mass_{i}'), a, 8, 2)
    force_per_fastener_closing_transverse.append(force_per_fastener.flatten())

force_per_fastener_closing_transverse_array = np.array(force_per_fastener_closing_transverse)

# pitch limits as given in the reader (based on the material of the plate)
PITCH_LIMITS = {  # (min, max) in multiples of D (= diameter)
    "metal": (2.0, 3.0),
    "composite": (4.0, 5.0),
}


class Bearing:
    def __init__(
        self,
        diameters,
        t,
        width,
        height,
        e_1,
        e_2,
        f_x,
        f_z,
        sigma_br,
        material="metal",
        safety_factor=1.5,
    ):
        material = material.lower()
        if material not in PITCH_LIMITS:
            raise ValueError(f"Material must be one of {list(PITCH_LIMITS)}")
        self.material = material

        self.fastener_diameters = np.array(diameters, dtype=float)
        self.n_f = len(self.fastener_diameters)

        # Add a check for the number of fasteners. In this design we need more than the default 4 (one at each corner) & we want n_f to be even
        if self.n_f < 4 or self.n_f % 2 != 0:
            raise ValueError("Number of fasteners must be even and >= 4")

        # Define geometric parameters
        self.w, self.h, self.t = width, height, t
        self.e_1, self.e_2 = e_1, e_2

        # Define forces and stresses
        self.f_x, self.f_z = f_x, f_z
        self.sigma_plate, self.sf = sigma_br, safety_factor

        # Pass the calculation for area here
        self.area = np.pi * (self.fastener_diameters**2) / 4


    # Now we will assume symmetry and thus cg will always lie in the middle between the fasteners. So My will be zero
    def get_bearing_forces_closing_transverse(self, plane:str):
        '''here we will need to split between the horizontal and vertical plane,
        we will also need to get the force per floor. We get the forces for the attachments between the transverse
        and closing panels. Note that due to symmetry the inplane moment to be considered will be zero.'''
        
        #Start with the forces between the closing panel and the transverse panel. We will start from floor 0 and move to floor 2 (the top transverse panel).
        for i in range(n_transverse):
            if plane == "vertical":
                f_inplane_x = force_per_fastener_closing_transverse_array[i, 0] 
                f_inplane_y = 0 
                f_inplane_z = force_per_fastener_closing_transverse_array[i, 2]

            if plane == "horizontal":
                f_inplane_x = force_per_fastener_closing_transverse_array[i, 0]
                f_inplane_y = force_per_fastener_closing_transverse_array[i, 1]
                f_inplane_z = 0

    def get_bearing_forces_shell_transverse(self, plane:str):
        '''here no loop is needed as the force is the same'''
        if plane == "vertical":
            f_inplane_x = force_per_connection_fastener[0]
            f_inplane_y = 0
            f_inplane_z = force_per_connection_fastener[2]
            pass

        if plane =="horizontal":
            f_inplane_x = force_per_connection_fastener[0]
            f_inplane_y = force_per_connection_fastener[1]
            f_inplane_z = 0
            
                        
    # Solving 4.7
    def calculate_bearing_stress(self):
        self.bearing_stress = self.final_forces / (self.fastener_diameters * self.t)
        # calculate the margin of safety (according to eq. 4.9 in the reader: ALLOWABLE/APPLIED - 1)
        self.ms = (self.sigma_plate) / (self.sf * self.bearing_stress) - 1
        return self.ms

    def analyse(self):
        self.area = (self.fastener_diameters**2) * (np.pi / 4)
        self.position_matrix()  # raises ValueError if fasteners overlap
        self.determine_cg()
        self.calculate_forces()
        return self.calculate_bearing_stress()

    def iterate(self, d_start=0.5e-3, delta_d=1e-4, d_limit=0.05):
        '''
        Logic of iteration:
        1. Pick a starting diameter and a step size (delta_d).
        2. Set all fasteners to a certain diameter (the team is going to proceed with this assumption to simplify things)
        3. Run analyse() to get the initial margin of safety (MS) for every fastener
        4. If the worst MS>=0 everything passes and we are done.
        5. If not, add one step to D and start again.
        '''
        n_steps = int((d_limit - d_start) / delta_d)
        for k in range(n_steps):
            D = d_start + k * delta_d
            #now every iteration all the diameters will be changing so make an array that ensures this happens 
            self.fastener_diameters = np.full(self.n_f, D)
            try: 
                #starting from very small diameters (in our iteration) can result in very big pitches which would cause the warning to hit all the time
                #to avoid this from happening catch this warning and ignore it
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    ms = self.analyse()
                #however if we ran the analysis in line 186 and an error occured immediately stop the analysis
            except ValueError as err:
                raise RuntimeError(f"Geometry is infeasible at D = {D*1e3:.2f} mm before bearing passed: {err}. "
                "Increase w/h, reduce n_f, or increase t."
            ) from err
            if ms.min() >= 0:
                #now re-run the analysis one final time with all the warnings enabled (it might be the final time and we need
                #the pitch wanrings to be sure we are not overdesigning)
                self.analyse()
                A_tot = np.sum(self.area)
                return A_tot, self.fastener_diameters
            
        #however if it didn't converge --> increase number of fasteners or thickness
        raise RuntimeError("No D below d_limit satisfies bearing; increase t or n_f")

    '''
    to use the following two methods run first the code to find min_t. Then try a value larger than this and see its margin.
    note that since the wall is much larger the edge distance is not a concern
    '''
    #now calculate the minimum thickness for the wall (sf * stress = s_allow --> stress = s_allow/sf = forces/d*t):
    def compute_min_t(self, sigma_allow_wall):
        min_thicknesses = (self.sf * self.final_forces)/(self.fastener_diameters*sigma_allow_wall)
        #the most heavily loaded fastener governs
        min_t = np.max(min_thicknesses) 
        return min_t 
    
    #additional calculations for wall thinkness to ensure the wall will not fail
    def wall_bearing_margin(self, t, sigma_allow_wall):
        #sigma_allow_wall is the allowable bearing stress for the wall based on its material
        stress = self.final_forces/(self.fastener_diameters * t)
        ms_wall = sigma_allow_wall/(self.sf * stress) - 1
        return ms_wall

#checking if the code works as it should
b = Bearing(
    diameters=[0.008] * 6, 
    t=0.0062, 
    width=0.1025, 
    height=0.072, 
    e_1=0.016, 
    e_2=0.016, 
    f_x=2295.54, 
    f_z=688.67, 
    sigma_br=145e6,
    material = "metal",
    safety_factor=1.5
)

total_area, opt_diameters = b.iterate(d_start=0.0005, delta_d=0.5e-7, d_limit=0.02)
print("\n--- Iteration Sizing ---")
print(f"Converged Fastener Diameter: {opt_diameters[0]*1000:.2f} mm")
print(f"Total Fastener Cross-Sectional Area: {total_area:.6e} m²")

margins = b.analyse()
print("--- Main Analysis ---")
print("Fastener Margins of Safety (MS):", margins)
print("Center of Gravity (CG):", b.cg_pos)
print("Final Fastener Forces (Pi):", b.final_forces)

min_thickness = b.compute_min_t(sigma_allow_wall=280e6)
wall_margins = b.wall_bearing_margin(t=0.012, sigma_allow_wall=130e6)
print("\n--- Wall Checks ---")
print(f"Minimum Required Wall Thickness: {min_thickness*1000:.3f} mm")
print("Wall Bearing Margins of Safety (for t=24mm):", wall_margins)
