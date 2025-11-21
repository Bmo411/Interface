import React from 'react';
import { Joystick } from 'react-joystick-component';

const JoystickControl = ({ onMove, onStop }) => {
    const handleMove = (event) => {
        // event.x and event.y are between -1 and 1 (approx) depending on distance
        // We map them to velocities.
        // Assuming max joystick distance corresponds to max velocity.
        // In omnidirectional drive:
        // y axis -> vx (forward/backward)
        // x axis -> vy (left/right) - Note: check coordinate frame

        // Robot Frame: X is forward, Y is Left (standard ROS) or Right?
        // User code:
        // W (Forward) -> vx > 0
        // A (Left) -> vy < 0 (User code says "A=Izq" and vy is negative)
        // D (Right) -> vy > 0

        // Joystick:
        // Y is positive up (Forward)
        // X is positive right (Right)

        const vx = event.y;
        const vy = event.x;

        onMove(vx, vy);
    };

    const handleStop = () => {
        onStop();
    };

    return (
        <div className="flex flex-col items-center justify-center p-4 bg-gray-800 rounded-2xl shadow-lg border border-gray-700">
            <h3 className="text-gray-400 mb-4 font-semibold tracking-wider text-sm">MOVEMENT</h3>
            <Joystick
                size={120}
                sticky={false}
                baseColor="#1f2937"
                stickColor="#3b82f6"
                move={handleMove}
                stop={handleStop}
            />
            <div className="mt-4 text-xs text-gray-500">
                Drag to move
            </div>
        </div>
    );
};

export default JoystickControl;
