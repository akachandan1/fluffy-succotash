import { Config } from "@remotion/cli/config";

/**
 * Remotion Configuration
 *
 * This file configures the Remotion CLI and bundler settings.
 * For more options, see: https://www.remotion.dev/docs/config
 */

// Set the entry point for your compositions
Config.setEntryPoint("./src/index.ts");

// Set the output directory for rendered videos
Config.setOutputLocation("./out");

// Enable source maps for better debugging
Config.setSourceMapEnabled(true);

// Set the default codec for rendering
Config.setCodec("h264");

// Set the pixel format for better compatibility
Config.setPixelFormat("yuv420p");

// Configure the bundler to use ESBuild for faster builds
Config.overrideWebpackConfig((currentConfig) => {
  return {
    ...currentConfig,
    resolve: {
      ...currentConfig.resolve,
      extensions: [".ts", ".tsx", ".js", ".jsx", ".json"],
    },
  };
});
