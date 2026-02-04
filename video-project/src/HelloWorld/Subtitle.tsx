import React from "react";
import {
  interpolate,
  useCurrentFrame,
  spring,
  useVideoConfig,
} from "remotion";

/**
 * Props for the Subtitle component
 */
interface SubtitleProps {
  text: string;
}

/**
 * Subtitle Component
 *
 * Displays an animated subtitle with typewriter effect.
 */
export const Subtitle: React.FC<SubtitleProps> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Entrance animation
  const entrance = spring({
    frame,
    fps,
    config: {
      damping: 100,
      stiffness: 50,
    },
  });

  // Fade in
  const opacity = interpolate(frame, [0, 20], [0, 0.8], {
    extrapolateRight: "clamp",
  });

  // Slide up
  const translateY = interpolate(frame, [0, 20], [30, 0], {
    extrapolateRight: "clamp",
  });

  // Typewriter effect - show characters progressively
  const charactersToShow = Math.floor(
    interpolate(frame, [0, 60], [0, text.length], {
      extrapolateRight: "clamp",
    })
  );

  const displayedText = text.slice(0, charactersToShow);
  const cursor = frame % 30 < 15 ? "|" : "";

  return (
    <div
      style={{
        position: "absolute",
        bottom: "25%",
        width: "100%",
        textAlign: "center",
        transform: `translateY(${translateY}px) scale(${entrance})`,
        opacity,
      }}
    >
      <p
        style={{
          fontFamily: "monospace",
          fontSize: 28,
          color: "rgba(255, 255, 255, 0.7)",
          margin: 0,
          padding: "0 40px",
          letterSpacing: "0.05em",
        }}
      >
        {displayedText}
        <span style={{ opacity: charactersToShow < text.length ? 1 : 0.5 }}>
          {cursor}
        </span>
      </p>
    </div>
  );
};
