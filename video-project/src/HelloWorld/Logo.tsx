import React from "react";
import {
  interpolate,
  useCurrentFrame,
  spring,
  useVideoConfig,
} from "remotion";

/**
 * Props for the Logo component
 */
interface LogoProps {
  size?: number;
}

/**
 * Logo Component
 *
 * An animated geometric logo with rotation and scaling effects.
 */
export const Logo: React.FC<LogoProps> = ({ size = 200 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Spring animation for entrance
  const entrance = spring({
    frame,
    fps,
    config: {
      damping: 50,
      stiffness: 200,
      mass: 1,
    },
  });

  // Continuous rotation
  const rotation = interpolate(frame, [0, 150], [0, 360]);

  // Pulsing scale effect
  const pulse = interpolate(
    frame,
    [0, 30, 60, 90, 120, 150],
    [1, 1.1, 1, 1.1, 1, 1.1]
  );

  // Color shifting
  const hue = interpolate(frame, [0, 150], [200, 280]);

  return (
    <div
      style={{
        position: "absolute",
        top: "20%",
        left: "50%",
        transform: `translate(-50%, -50%) scale(${entrance * pulse}) rotate(${rotation}deg)`,
      }}
    >
      <svg
        width={size}
        height={size}
        viewBox="0 0 100 100"
        style={{
          filter: `drop-shadow(0 0 20px hsla(${hue}, 80%, 60%, 0.5))`,
        }}
      >
        {/* Outer ring */}
        <circle
          cx="50"
          cy="50"
          r="45"
          fill="none"
          stroke={`hsl(${hue}, 80%, 60%)`}
          strokeWidth="3"
          strokeDasharray="10 5"
        />

        {/* Middle ring */}
        <circle
          cx="50"
          cy="50"
          r="35"
          fill="none"
          stroke={`hsl(${hue + 30}, 80%, 60%)`}
          strokeWidth="2"
        />

        {/* Inner polygon */}
        <polygon
          points="50,20 75,40 70,70 30,70 25,40"
          fill={`hsl(${hue + 60}, 70%, 50%)`}
          opacity={0.8}
        />

        {/* Center dot */}
        <circle cx="50" cy="50" r="8" fill="white" />

        {/* Video icon in center */}
        <polygon points="46,45 46,55 56,50" fill={`hsl(${hue}, 80%, 40%)`} />
      </svg>
    </div>
  );
};
