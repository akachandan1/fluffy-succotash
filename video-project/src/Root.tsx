import React from "react";
import { Composition } from "remotion";
import { HelloWorld } from "./HelloWorld";
import { Logo } from "./HelloWorld/Logo";

/**
 * RemotionRoot Component
 *
 * This component registers all available video compositions.
 * Each Composition defines a video template with specific settings.
 */
export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Main HelloWorld composition - 5 second video at 30fps */}
      <Composition
        id="HelloWorld"
        component={HelloWorld}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          titleText: "Welcome to Remotion",
          titleColor: "#ffffff",
          backgroundColor: "#0a0a23",
        }}
      />

      {/* Logo only composition - 3 second video */}
      <Composition
        id="LogoAnimation"
        component={Logo}
        durationInFrames={90}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          size: 200,
        }}
      />

      {/* Square format for social media */}
      <Composition
        id="HelloWorld-Square"
        component={HelloWorld}
        durationInFrames={150}
        fps={30}
        width={1080}
        height={1080}
        defaultProps={{
          titleText: "Hello World!",
          titleColor: "#00d4ff",
          backgroundColor: "#1a1a2e",
        }}
      />

      {/* Vertical format for stories/reels */}
      <Composition
        id="HelloWorld-Vertical"
        component={HelloWorld}
        durationInFrames={150}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          titleText: "Remotion Video",
          titleColor: "#ff6b6b",
          backgroundColor: "#2d2d44",
        }}
      />
    </>
  );
};
