import React, { useEffect, useRef } from 'react';

const Map = ({ x, y, theta }) => {
    const canvasRef = useRef(null);
    const SCALE = 100; // pixels per meter

    useEffect(() => {
        const canvas = canvasRef.current;
        const ctx = canvas.getContext('2d');
        const width = canvas.width;
        const height = canvas.height;

        // Clear
        ctx.clearRect(0, 0, width, height);

        // Draw Grid
        ctx.strokeStyle = '#374151';
        ctx.lineWidth = 1;
        ctx.beginPath();
        for (let i = 0; i < width; i += 50) {
            ctx.moveTo(i, 0);
            ctx.lineTo(i, height);
        }
        for (let i = 0; i < height; i += 50) {
            ctx.moveTo(0, i);
            ctx.lineTo(width, i);
        }
        ctx.stroke();

        // Draw Origin
        const cx = width / 2;
        const cy = height / 2;

        ctx.fillStyle = '#4b5563';
        ctx.beginPath();
        ctx.arc(cx, cy, 4, 0, 2 * Math.PI);
        ctx.fill();

        // Robot Position
        // Transform coordinates:
        // Canvas Y is down, Robot Y is usually "Left" or "Up" depending on frame.
        // Assuming Standard: X=Forward (Up on screen?), Y=Left (Left on screen?)
        // Let's map:
        // Screen X = cx - y * SCALE (Right is -Y) ... wait
        // Let's stick to standard Cartesian on screen:
        // Screen X = cx + y * SCALE (Right is +Y)
        // Screen Y = cy - x * SCALE (Up is +X)

        // User code: 
        // X is forward/backward
        // Y is left/right

        // Let's map X->Up, Y->Right
        const screenX = cx + y * SCALE;
        const screenY = cy - x * SCALE;

        // Draw Robot Body
        ctx.save();
        ctx.translate(screenX, screenY);
        // Rotate: -theta because canvas rotation is clockwise, theta is usually counter-clockwise
        // Also offset by -90 deg if 0 is "Right" but we want 0 to be "Up"
        ctx.rotate(-theta);

        // Robot shape (Square with direction indicator)
        ctx.fillStyle = '#3b82f6';
        ctx.shadowColor = '#3b82f6';
        ctx.shadowBlur = 10;
        ctx.beginPath();
        ctx.rect(-15, -15, 30, 30); // 30x30cm approx scaled? No just pixels
        ctx.fill();

        // Direction indicator (Triangle at front)
        ctx.fillStyle = '#60a5fa';
        ctx.beginPath();
        ctx.moveTo(0, -20);
        ctx.lineTo(10, -15);
        ctx.lineTo(-10, -15);
        ctx.closePath();
        ctx.fill();

        ctx.restore();

    }, [x, y, theta]);

    return (
        <div className="bg-gray-900 rounded-2xl overflow-hidden border border-gray-700 shadow-inner">
            <canvas
                ref={canvasRef}
                width={300}
                height={300}
                className="w-full h-full object-contain"
            />
        </div>
    );
};

export default Map;
