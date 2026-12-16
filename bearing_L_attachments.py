import numpy as np
import warnings
from test import computeLugForce

# panels configuration
n_sides = 4
n_transverse = 3
a = 9.80665 * np.array([[1.8], [1.8], [6.0]])

# mass of the sandwich panels
mass_closing = 4.49827695  # kg
mass_side = 5.622846188  # kg
mass_transverse = 4.023293002  # kg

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
        n_f,
        t,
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
        self.n_f = n_f

        # Add a check for the number of fasteners. In this design we need more than the default 4 (one at each corner) & we want n_f to be even
        if self.n_f < 4 or self.n_f % 2 != 0:
            raise ValueError("Number of fasteners must be even and >= 4")

        # Define the safety factor and the bearing stress
        self.sigma_plate, self.sf = sigma_br, safety_factor

    # Now we will assume symmetry and thus cg will always lie in the middle between the fasteners. So My will be zero
    def get_bearing_forces_closing_transverse(self, plane: str):
        """here we will need to split between the horizontal and vertical plane,
        we will also need to get the force per floor. We get the forces for the attachments between the transverse
        and closing panels. Note that due to symmetry the inplane moment to be considered will be zero.
        Also we assume the same material for the horizontal and vertical back-up plates of the L-attachments. So that the
        allowable bearing stress is the same."""

        self.vertical_plane_attachment_loads_ct = []
        self.thicknesses_vertical_plate_ct = []

        self.horizontal_plane_attachment_loads_ct = []
        self.thicknesses_horizontal_plate_ct = []

        # Start with the forces between the closing panel and the transverse panel. We will start from floor 0 and move to floor 2 (the top transverse panel).
        for i in range(n_transverse):
            if plane == "vertical":
                f_inplane_x = force_per_fastener_closing_transverse_array[i, 0]
                f_inplane_y = 0
                f_inplane_z = force_per_fastener_closing_transverse_array[i, 2]
                f_tot = np.sqrt(f_inplane_x**2 + f_inplane_y**2 + f_inplane_z**2)

                # now we can find the thickness for the back-up plate that each fastener would require and based on that get the maximum
                t_v_plate_ct = f_tot / (self.diameter * self.self.sigma_plate)

                # finally append the data to the lists
                self.vertical_plane_attachment_loads_ct.append[f_tot]
                self.thicknesses_vertical_plate_ct.append(t_v_plate_ct)

            if plane == "horizontal":
                f_inplane_x = force_per_fastener_closing_transverse_array[i, 0]
                f_inplane_y = force_per_fastener_closing_transverse_array[i, 1]
                f_inplane_z = 0
                f_tot = np.sqrt(f_inplane_x**2 + f_inplane_y**2 + f_inplane_z**2)

                # similarly as before we calculate the thickness for the horizontal back-up plate
                t_h_plate_ct = f_tot / (self.diameter * self.self.sigma_plate)

                # finally append the data to the lists
                self.horizontal_plane_attachment_loads_ct.append[f_tot]
                self.thicknesses_horizontal_plate_ct.append[t_h_plate_ct]

    def get_bearing_forces_shell_transverse(self, plane: str):
        """here no loop is needed as the force is the same for all floors
        And as before we assume the same material for the horizontal and vertical back-up plates of the L-attachments
        """

        self.vertical_plane_attachment_loads_st = []
        self.t_v_plate_st = t_v_plate_st

        self.horizontal_plane_attachment_loads_st = []
        self.t_h_plate_st = t_h_plate_st

        if plane == "vertical":
            f_inplane_x = force_per_connection_fastener[0]
            f_inplane_y = 0
            f_inplane_z = force_per_connection_fastener[2]
            f_tot = np.sqrt(f_inplane_x**2 + f_inplane_y**2 + f_inplane_z**2)

            t_v_plate_st = f_tot / (self.diameter * self.self.sigma_plate)

            self.vertical_plane_attachment_loads_st = [f_tot] * 3

        if plane == "horizontal":
            f_inplane_x = force_per_connection_fastener[0]
            f_inplane_y = force_per_connection_fastener[1]
            f_inplane_z = 0
            f_tot = np.sqrt(f_inplane_x**2 + f_inplane_y**2 + f_inplane_z**2)

            t_h_plate_st = f_tot / (self.diameter * self.self.sigma_plate)

            self.horizontal_plane_attachment_loads_st = [f_tot] * 3

    def report_initial_thicknesses(self):
        '''Here we report the initial thicknesses of the back-up plates of the L attachments before the iterations begin.
        We also include a safety factor of 1.15 (15%). '''

        self.thicknesses_vertical_plate_closing_transverse = 1.15 * self.thicknesses_vertical_plate_ct 
        self.thicknesses_horizontal_plate_closing_transverse = 1.15 * self.thicknesses_horizontal_plate_ct
        self.thickness_vertical_plate_shell_transverse = 1.15 * self.t_v_plate_st
        self.thicknesses_horizontal_plate_ct = 1.15 * self.t_h_plate_st

    def wall_bearing_check(self, sigma_allow_wall, sigma_allow_shell):
        '''We hereby write a code to ensure the shell and the panels (closing and transverse do not fail)'''
        

   


