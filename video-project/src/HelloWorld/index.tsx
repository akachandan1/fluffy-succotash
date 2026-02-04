import React from "react";
import {
  AbsoluteFill,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
  Sequence,
  spring,
} from "remotion";
import { Title } from "./Title";
import { Logo } from "./Logo";
import { Subtitle } from "./Subtitle";

/**
 * Props for the HelloWorld composition
 */
interface HelloWorldProps {
  titleText: string;
  titleColor: string;
  backgroundColor: string;
}

/**
 * HelloWorld Composition
 *
 * A sample video composition demonstrating Remotion's capabilities
 * including animations, sequences, and spring physics.
 */
export const HelloWorld: React.FC<HelloWorldProps> = ({
  titleText,
  titleColor,
  backgroundColor,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();

  // Background gradient animation
  const gradientProgress = interpolate(frame, [0, durationInFrames], [0, 360]);

  // Fade out at the end
  const fadeOut = interpolate(
    frame,
    [durationInFrames - 30, durationInFrames],
    [1, 0],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(${gradientProgress}deg, ${backgroundColor}, #16213e, ${backgroundColor})`,
        opacity: fadeOut,
      }}
    >
      {/* Logo appears first */}
      <Sequence from={0} durationInFrames={durationInFrames}>
        <Logo size={150} />
      </Sequence>

      {/* Title appears after logo animation */}
      <Sequence from={20} durationInFrames={durationInFrames - 20}>
        <Title titleText={titleText} titleColor={titleColor} />
      </Sequence>

      {/* Subtitle appears last */}
      <Sequence from={50} durationInFrames={durationInFrames - 50}>
        <Subtitle text="Built with React and Remotion" />
      </Sequence>

      {/* Frame counter for debugging */}
      <div
        style={{
          position: "absolute",
          bottom: 20,
          right: 20,
          fontFamily: "monospace",
          fontSize: 14,
          color: "rgba(255, 255, 255, 0.3)",
        }}
      >
        Frame: {frame} / {durationInFrames} | {fps}fps
      </div>
    </AbsoluteFill>
  );
};
