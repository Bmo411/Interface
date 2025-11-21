import time
import threading
import struct
import numpy as np
from .hardware import I2CWrapper
from .kinematics import Kinematics
from .pid import PIDController
from .odometry import Odometry

class RobotController:
    def __init__(self):
        self.running = False
        self.thread = None
        self.lock = threading.Lock()
        
        # Components
        self.hw = I2CWrapper()
        self.kinematics = Kinematics()
        self.odometry = Odometry(self.kinematics)
        
        self.pids = [
            PIDController(kp=1.2, ki=0.4, kd=0.05), # FL
            PIDController(kp=1.2, ki=0.4, kd=0.05), # FR
            PIDController(kp=1.2, ki=0.4, kd=0.05), # RL
            PIDController(kp=1.2, ki=0.4, kd=0.05)  # RR
        ]
        
        # State
        self.target_vx = 0.0
        self.target_vy = 0.0
        self.target_omega = 0.0
        
        self.current_velocities = [0.0, 0.0, 0.0, 0.0] # Wheel velocities
        self.enc_prev = [0, 0, 0, 0]
        self.last_enc_time = time.time()
        
        self.PULSES_PER_REV = 1560
        self.PWM_MAX = 100
        self.V_MAX = 50 # rad/s
        
        # Telemetry Data
        self.telemetry = {
            "x": 0, "y": 0, "theta": 0,
            "vx": 0, "vy": 0, "omega": 0,
            "battery": 0,
            "pids": [0, 0, 0, 0] # PWM values
        }

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._control_loop, daemon=True)
        self.thread.start()
        print("Robot Controller Started")

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        self.set_velocity(0, 0, 0)
        self.hw.write_block(0x33, [0, 0, 0, 0]) # Stop motors

    def set_velocity(self, vx, vy, omega):
        with self.lock:
            self.target_vx = vx
            self.target_vy = vy
            self.target_omega = omega

    def update_pid_tunings(self, kp, ki, kd):
        with self.lock:
            for pid in self.pids:
                pid.set_tunings(kp, ki, kd)
            print(f"PID Updated: {kp}, {ki}, {kd}")

    def get_telemetry(self):
        with self.lock:
            return self.telemetry.copy()

    def _read_encoders(self):
        data = self.hw.read_block(0x3C, 16)
        if not data:
            return [0, 0, 0, 0]
        
        try:
            # Convert bytes to integers (4 ints)
            # struct.unpack expects bytes, not list of ints
            byte_data = bytes(data)
            enc_curr = list(struct.unpack('iiii', byte_data))
            return enc_curr
        except Exception as e:
            print(f"Encoder Parse Error: {e}")
            return self.enc_prev

    def _control_loop(self):
        # Initialize encoders
        self.enc_prev = self._read_encoders()
        self.last_enc_time = time.time()
        
        while self.running:
            loop_start = time.time()
            
            # 1. Read Encoders & Calculate Real Velocity
            enc_curr = self._read_encoders()
            current_time = time.time()
            dt = current_time - self.last_enc_time
            
            if dt <= 0: dt = 0.01
            
            velocities = []
            for i in range(4):
                delta = enc_curr[i] - self.enc_prev[i]
                # Handle overflow if necessary, but assuming 32-bit int is fine for now
                vel_rad_s = (delta / dt) * (2 * np.pi / self.PULSES_PER_REV)
                if abs(vel_rad_s) > 200: vel_rad_s = 0 # Filter spikes
                velocities.append(vel_rad_s)
            
            self.current_velocities = velocities
            self.enc_prev = enc_curr
            self.last_enc_time = current_time
            
            # 2. Update Odometry
            self.odometry.update(velocities)
            pose = self.odometry.get_pose()
            
            # 3. Calculate Target Wheel Velocities
            with self.lock:
                vx, vy, omega = self.target_vx, self.target_vy, self.target_omega
            
            target_wheel_vels = self.kinematics.inverse_kinematics(vx, vy, omega)
            
            # Normalize if exceeding max
            max_v = np.max(np.abs(target_wheel_vels))
            if max_v > self.V_MAX:
                target_wheel_vels = target_wheel_vels * (self.V_MAX / max_v)
                
            # 4. PID Control & PWM Calculation
            pwm_values = []
            
            # Feedforward base
            # Note: User code inverted indices 1 and 2 for PWM calculation
            ff_vels = target_wheel_vels.copy()
            ff_vels[1] *= -1
            ff_vels[2] *= -1
            
            pwm_base = (ff_vels / self.V_MAX) * self.PWM_MAX
            pwm_base = np.clip(pwm_base, -self.PWM_MAX, self.PWM_MAX)
            
            for i in range(4):
                target = target_wheel_vels[i]
                # Invert target for PID logic as per user code
                if i == 1 or i == 2:
                    target *= -1
                    
                correction = self.pids[i].update(target, velocities[i])
                pwm = int(pwm_base[i] + correction)
                pwm = max(min(pwm, self.PWM_MAX), -self.PWM_MAX)
                pwm_values.append(pwm)
                
            # 5. Send to Motors
            self.hw.write_block(0x33, pwm_values)
            
            # 6. Update Telemetry
            with self.lock:
                self.telemetry = {
                    "x": pose[0],
                    "y": pose[1],
                    "theta": pose[2],
                    "vx": vx,
                    "vy": vy,
                    "omega": omega,
                    "battery": 0, # TODO: Read battery occasionally
                    "pids": pwm_values,
                    "wheel_vels": velocities
                }
            
            # Sleep to maintain loop rate (e.g., 20Hz = 0.05s)
            elapsed = time.time() - loop_start
            if elapsed < 0.05:
                time.sleep(0.05 - elapsed)
