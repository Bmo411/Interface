import time
import numpy as np

class PIDController:
    def __init__(self, kp=1.2, ki=0.4, kd=0.05, limit=100):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.limit = limit
        
        self.prev_error = 0
        self.integral = 0
        self.last_time = time.time()
        
    def update(self, setpoint, measurement):
        current_time = time.time()
        dt = current_time - self.last_time
        
        if dt <= 0:
            dt = 0.01
            
        error = setpoint - measurement
        
        # Proportional
        P = self.kp * error
        
        # Integral
        self.integral += error * dt
        self.integral = np.clip(self.integral, -30, 30) # Anti-windup
        I = self.ki * self.integral
        
        # Derivative
        derivative = (error - self.prev_error) / dt
        D = self.kd * derivative
        
        output = P + I + D
        output = np.clip(output, -self.limit, self.limit)
        
        self.prev_error = error
        self.last_time = current_time
        
        return output
    
    def reset(self):
        self.prev_error = 0
        self.integral = 0
        self.last_time = time.time()

    def set_tunings(self, kp, ki, kd):
        self.kp = kp
        self.ki = ki
        self.kd = kd
