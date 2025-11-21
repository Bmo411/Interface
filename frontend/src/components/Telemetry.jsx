import React from 'react';
import { Activity, Battery, Compass, Navigation } from 'lucide-react';

const Telemetry = ({ data }) => {
    const { x, y, theta, vx, vy, omega, battery } = data;

    const StatCard = ({ icon: Icon, label, value, unit, color = "text-blue-400" }) => (
        <div className="bg-gray-800 p-3 rounded-xl border border-gray-700 flex items-center space-x-3">
            <div className={`p-2 rounded-lg bg-gray-900 ${color}`}>
                <Icon size={20} />
            </div>
            <div>
                <p className="text-xs text-gray-500 uppercase font-bold">{label}</p>
                <p className="text-lg font-mono text-white font-semibold">
                    {value !== undefined ? value.toFixed(2) : '0.00'} <span className="text-xs text-gray-600">{unit}</span>
                </p>
            </div>
        </div>
    );

    return (
        <div className="grid grid-cols-2 gap-3 w-full max-w-md">
            <StatCard icon={Navigation} label="Pos X" value={x} unit="m" color="text-emerald-400" />
            <StatCard icon={Navigation} label="Pos Y" value={y} unit="m" color="text-emerald-400" />
            <StatCard icon={Compass} label="Heading" value={theta * (180 / Math.PI)} unit="deg" color="text-purple-400" />
            <StatCard icon={Battery} label="Battery" value={battery} unit="V" color={battery < 11 ? "text-red-400" : "text-green-400"} />

            <div className="col-span-2 bg-gray-800 p-3 rounded-xl border border-gray-700">
                <div className="flex justify-between items-center mb-2">
                    <p className="text-xs text-gray-500 uppercase font-bold">Velocity Vector</p>
                    <Activity size={16} className="text-blue-400" />
                </div>
                <div className="grid grid-cols-3 gap-2 text-center">
                    <div>
                        <p className="text-xs text-gray-600">Vx</p>
                        <p className="font-mono text-white">{vx?.toFixed(2)}</p>
                    </div>
                    <div>
                        <p className="text-xs text-gray-600">Vy</p>
                        <p className="font-mono text-white">{vy?.toFixed(2)}</p>
                    </div>
                    <div>
                        <p className="text-xs text-gray-600">ω</p>
                        <p className="font-mono text-white">{omega?.toFixed(2)}</p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Telemetry;
