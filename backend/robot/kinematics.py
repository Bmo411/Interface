import numpy as np

class Kinematics:
    def __init__(self):
        # Kinematic Parameters
        self.R = 0.048
        self.l1 = 0.097
        self.l2 = 0.109
        self.V_MAX = 50 # Max wheel velocity rad/s (estimated from code)
        
        # Inverse Kinematics Matrix (Robot -> Wheels)
        # [v1, v2, v3, v4] = W * [vx, vy, wz]
        self.W = (1 / self.R) * np.array([
            [1, -1, (self.l1 + self.l2)],
            [1,  1, (self.l1 + self.l2)],
            [1,  1, -(self.l1 + self.l2)],
            [1, -1, -(self.l1 + self.l2)]
        ])

        # Forward Kinematics Matrix (Wheels -> Robot)
        # [vx, vy, wz] = W_inv * [v1, v2, v3, v4]
        self.W_inv = np.linalg.pinv(self.W)

    def inverse_kinematics(self, vx, vy, omega):
        """
        Calculate wheel velocities from robot velocities.
        """
        V = np.array([vx, vy, omega])
        wheel_velocities = np.dot(self.W, V)
        return wheel_velocities

    def forward_kinematics(self, wheel_velocities):
        """
        Calculate robot velocities from wheel velocities.
        wheel_velocities: list or array of 4 values [FL, FR, RL, RR]
        """
        vel_robot = np.dot(self.W_inv, wheel_velocities)
        # Adjust signs based on original code logic if needed
        # Original code: vx = -vel_robot[1], vy = -vel_robot[0]
        # Let's stick to standard first, but the user code had specific flips.
        # User code:
        # vx = -vel_robot[1]
        # vy = -vel_robot[0]
        # omega = vel_robot[2]
        
        # We will return the raw calculation here, and handle coordinate frames in Odometry
        return vel_robot
