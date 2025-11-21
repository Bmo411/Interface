import React, { useEffect, useState } from 'react';
import io from 'socket.io-client';
import JoystickControl from './components/Joystick';
import Telemetry from './components/Telemetry';
import Map from './components/Map';
import { Settings, Wifi, WifiOff } from 'lucide-react';

// Connect to the backend on the same host, port 5000
const socket = io(`http://${window.location.hostname}:5000`);

function App() {
  const [connected, setConnected] = useState(false);
  const [telemetry, setTelemetry] = useState({
    x: 0, y: 0, theta: 0,
    vx: 0, vy: 0, omega: 0,
    battery: 0
  });

  useEffect(() => {
    socket.on('connect', () => setConnected(true));
    socket.on('disconnect', () => setConnected(false));

    socket.on('telemetry', (data) => {
      setTelemetry(data);
    });

    return () => {
      socket.off('connect');
      socket.off('disconnect');
      socket.off('telemetry');
    };
  }, []);

  const handleMove = (vx, vy) => {
    // Scale joystick input (approx -1 to 1) to max velocity
    // Max speed 0.5 m/s
    const MAX_SPEED = 0.5;
    const MAX_OMEGA = 2.0;

    // Simple mapping: 
    // Joystick Y -> Vx
    // Joystick X -> Omega (Turn) OR Vy (Strafe)?
    // For Holonomic:
    // We need a way to switch modes or use 2 joysticks?
    // Or: Joystick = Translation (Vx, Vy), Rotation = Buttons?
    // Or: Joystick X = Omega (Differential drive style)

    // Let's implement Holonomic mixing on one joystick for now:
    // Y = Forward/Back
    // X = Strafe Left/Right
    // Rotation? Maybe add sliders or buttons for rotation.

    // Let's try: Joystick = Translation. 
    // Add two buttons for rotation.

    socket.emit('move', {
      vx: vx * MAX_SPEED,
      vy: vy * MAX_SPEED,
      omega: 0 // Handled separately
    });
  };

  const handleRotate = (dir) => {
    socket.emit('move', { vx: 0, vy: 0, omega: dir * 1.0 });
  };

  const handleStop = () => {
    socket.emit('move', { vx: 0, vy: 0, omega: 0 });
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white font-sans selection:bg-blue-500 selection:text-white">
      {/* Header */}
      <header className="bg-gray-900 border-b border-gray-800 p-4 flex justify-between items-center sticky top-0 z-50 backdrop-blur-md bg-opacity-80">
        <div className="flex items-center space-x-3">
          <div className="w-3 h-3 rounded-full bg-blue-500 animate-pulse"></div>
          <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
            OMNI-BOT <span className="font-light text-gray-500">CONTROLLER</span>
          </h1>
        </div>
        <div className="flex items-center space-x-4">
          <div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-xs font-bold ${connected ? 'bg-green-900 text-green-400' : 'bg-red-900 text-red-400'}`}>
            {connected ? <Wifi size={14} /> : <WifiOff size={14} />}
            <span>{connected ? 'ONLINE' : 'OFFLINE'}</span>
          </div>
          <button className="p-2 hover:bg-gray-800 rounded-full transition-colors">
            <Settings size={20} className="text-gray-400" />
          </button>
        </div>
      </header>

      <main className="p-6 max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Left Column: Controls */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-gray-900 p-6 rounded-3xl border border-gray-800 shadow-2xl">
            <h2 className="text-gray-400 text-xs font-bold uppercase tracking-widest mb-6">Manual Control</h2>

            <div className="flex justify-center mb-8">
              <JoystickControl onMove={handleMove} onStop={handleStop} />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <button
                onMouseDown={() => handleRotate(1)}
                onMouseUp={handleStop}
                onTouchStart={() => handleRotate(1)}
                onTouchEnd={handleStop}
                className="bg-gray-800 hover:bg-gray-700 active:bg-blue-600 text-gray-300 font-bold py-4 rounded-xl transition-all border border-gray-700 shadow-lg flex flex-col items-center"
              >
                <span className="text-2xl mb-1">↺</span>
                <span className="text-xs">ROTATE LEFT</span>
              </button>
              <button
                onMouseDown={() => handleRotate(-1)}
                onMouseUp={handleStop}
                onTouchStart={() => handleRotate(-1)}
                onTouchEnd={handleStop}
                className="bg-gray-800 hover:bg-gray-700 active:bg-blue-600 text-gray-300 font-bold py-4 rounded-xl transition-all border border-gray-700 shadow-lg flex flex-col items-center"
              >
                <span className="text-2xl mb-1">↻</span>
                <span className="text-xs">ROTATE RIGHT</span>
              </button>
            </div>
          </div>
        </div>

        {/* Middle Column: Map & Visuals */}
        <div className="lg:col-span-1">
          <div className="bg-gray-900 p-1 rounded-3xl border border-gray-800 shadow-2xl h-full min-h-[300px] flex flex-col">
            <div className="p-5 flex-grow flex flex-col">
              <h2 className="text-gray-400 text-xs font-bold uppercase tracking-widest mb-4">Spatial Awareness</h2>
              <div className="flex-grow flex items-center justify-center bg-gray-950 rounded-2xl border border-gray-800 relative overflow-hidden">
                <Map x={telemetry.x} y={telemetry.y} theta={telemetry.theta} />

                {/* Overlay Info */}
                <div className="absolute bottom-4 right-4 bg-black/50 backdrop-blur px-3 py-1 rounded-lg border border-white/10">
                  <p className="text-[10px] text-gray-400">SCALE: 100px/m</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Telemetry */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-gray-900 p-6 rounded-3xl border border-gray-800 shadow-2xl">
            <h2 className="text-gray-400 text-xs font-bold uppercase tracking-widest mb-6">System Status</h2>
            <Telemetry data={telemetry} />
          </div>

          <div className="bg-gray-900 p-6 rounded-3xl border border-gray-800 shadow-2xl">
            <h2 className="text-gray-400 text-xs font-bold uppercase tracking-widest mb-4">Quick Actions</h2>
            <div className="space-y-3">
              <button
                onClick={() => socket.emit('reset_odometry')}
                className="w-full py-3 bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/30 rounded-xl text-sm font-bold transition-colors"
              >
                RESET ODOMETRY
              </button>
              <button className="w-full py-3 bg-blue-500/10 hover:bg-blue-500/20 text-blue-400 border border-blue-500/30 rounded-xl text-sm font-bold transition-colors">
                CALIBRATE SENSORS
              </button>
            </div>
          </div>
        </div>

      </main>
    </div>
  );
}

export default App;
