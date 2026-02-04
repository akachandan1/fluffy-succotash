import React from "react";
import {
  interpolate,
  useCurrentFrame,
  spring,
  useVideoConfig,
} from "remotion";

/**
 * Props for the Title component
 */
interface TitleProps {
  titleText: string;
  titleColor: string;
}

/**
 * Title Component
 *
 * Displays an animated title with spring physics and fade-in effects.
 */
export const Title: React.FC<TitleProps> = ({ titleText, titleColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Spring animation for scale
  const scale = spring({
    frame,
    fps,
    config: {
      damping: 200,
      stiffness: 100,
      mass: 0.5,
    },
  });

  // Fade in opacity
  const opacity = interpolate(frame, [0, 30], [0, 1], {
    extrapolateRight: "clamp",
  });

  // Slide up animation
  const translateY = interpolate(frame, [0, 30], [50, 0], {
    extrapolateRight: "clamp",
  });

  // Text shadow glow effect
  const glowIntensity = interpolate(frame, [0, 60, 120], [0, 20, 10]);

  return (
    <div
      style={{
        position: "absolute",
        top: "50%",
        width: "100%",
        textAlign: "center",
        transform: `translateY(-50%) translateY(${translateY}px) scale(${scale})`,
        opacity,
      }}
    >
      <h1
        style={{
          fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
          fontSize: 80,
          fontWeight: 700,
          color: titleColor,
          margin: 0,
          padding: "0 40px",
          textShadow: `0 0 ${glowIntensity}px ${titleColor}, 0 0 ${glowIntensity * 2}px ${titleColor}`,
          letterSpacing: "-0.02em",
        }}
      >
        {titleText}
      </h1>
    </div>
  );
};
