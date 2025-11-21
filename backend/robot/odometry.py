import time
import math
import numpy as np

class Odometry:
    def __init__(self, kinematics):
        self.kinematics = kinematics
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0
        
        self.last_time = time.time()
        self.enabled = True # Enabled by default in this architecture
        
    def update(self, wheel_velocities):
        """
        Update pose based on wheel velocities [FL, FR, RL, RR] (rad/s)
        """
        if not self.enabled:
            return
            
        current_time = time.time()
        dt = current_time - self.last_time
        
        if dt <= 0 or dt > 1.0:
            self.last_time = current_time
            return

        # Forward Kinematics: Wheels -> Robot Frame
        vel_robot = self.kinematics.forward_kinematics(wheel_velocities)
        
        # Coordinate mapping from user code:
        # vx = -vel_robot[1]
        # vy = -vel_robot[0]
        # omega = vel_robot[2]
        vx = -vel_robot[1]
        vy = -vel_robot[0]
        omega = vel_robot[2]
        
        # Filter noise
        if abs(vx) > 2.0 or abs(vy) > 2.0 or abs(omega) > 10.0:
            self.last_time = current_time
            return
            
        # Integrate (Global Frame)
        # x_dot = vx * cos(theta) - vy * sin(theta)
        # y_dot = vx * sin(theta) + vy * cos(theta)
        
        self.x += (vx * math.cos(self.theta) - vy * math.sin(self.theta)) * dt
        self.y += (vx * math.sin(self.theta) + vy * math.cos(self.theta)) * dt
        self.theta += omega * dt
        
        # Normalize theta
        self.theta = math.atan2(math.sin(self.theta), math.cos(self.theta))
        
        self.last_time = current_time
        
    def get_pose(self):
        return self.x, self.y, self.theta
        
    def reset(self, x=0, y=0, theta=0):
        self.x = x
        self.y = y
        self.theta = theta
        self.last_time = time.time()
