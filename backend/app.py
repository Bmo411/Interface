from flask import Flask
from flask_socketio import SocketIO, emit
import time
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
# Use threading mode for compatibility
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

from robot.controller import RobotController

# Initialize Robot Controller
robot = RobotController()

def telemetry_loop():
    """Background task to send telemetry to clients"""
    while True:
        data = robot.get_telemetry()
        socketio.emit('telemetry', data)
        socketio.sleep(0.1) # 10Hz update rate

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('status', {'msg': 'Connected to Robot'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')
    # Optional: Stop robot on disconnect safety feature
    # robot.set_velocity(0, 0, 0)

@socketio.on('move')
def handle_move(data):
    """
    data: { 'vx': float, 'vy': float, 'omega': float }
    """
    vx = float(data.get('vx', 0))
    vy = float(data.get('vy', 0))
    omega = float(data.get('omega', 0))
    
    # print(f"Move: vx={vx}, vy={vy}, w={omega}")
    robot.set_velocity(vx, vy, omega)

@socketio.on('update_pid')
def handle_pid(data):
    kp = float(data.get('kp', 1.2))
    ki = float(data.get('ki', 0.4))
    kd = float(data.get('kd', 0.05))
    
    robot.update_pid_tunings(kp, ki, kd)
    emit('pid_status', {'msg': 'PID Updated'})

@socketio.on('reset_odometry')
def handle_reset_odom():
    robot.odometry.reset()
    print("Odometry Reset")

if __name__ == '__main__':
    print("Starting Robot Controller...")
    robot.start()
    
    # Start telemetry background task
    socketio.start_background_task(telemetry_loop)
    
    print("Starting Web Server on 0.0.0.0:5000")
    socketio.run(app, host='0.0.0.0', port=5000)
