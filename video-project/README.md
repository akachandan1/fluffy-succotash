# Video Project

A programmatic video creation project built with [Remotion](https://remotion.dev) and React.

## Getting Started

### Prerequisites

- Node.js 18+
- npm or yarn

### Installation

```bash
npm install
```

### Development

Start the Remotion Studio to preview your videos:

```bash
npm start
```

This will open a browser window where you can preview and edit your video compositions in real-time.

### Rendering Videos

Render the main composition to MP4:

```bash
npm run render
```

Render as GIF:

```bash
npm run render-gif
```

Render a single frame as PNG:

```bash
npm run render-png
```

## Project Structure

```
video-project/
├── src/
│   ├── index.ts          # Entry point - registers the root
│   ├── Root.tsx          # Defines all compositions
│   └── HelloWorld/       # Sample composition
│       ├── index.tsx     # Main composition component
│       ├── Title.tsx     # Animated title component
│       ├── Logo.tsx      # Animated logo component
│       └── Subtitle.tsx  # Typewriter subtitle component
├── public/               # Static assets
├── out/                  # Rendered output (gitignored)
├── remotion.config.ts    # Remotion configuration
├── tsconfig.json         # TypeScript configuration
└── package.json          # Dependencies and scripts
```

## Available Compositions

| ID | Resolution | Duration | Description |
|----|------------|----------|-------------|
| `HelloWorld` | 1920x1080 | 5s | Main demo composition (16:9) |
| `LogoAnimation` | 1920x1080 | 3s | Logo-only animation |
| `HelloWorld-Square` | 1080x1080 | 5s | Square format for social media |
| `HelloWorld-Vertical` | 1080x1920 | 5s | Vertical format for stories/reels |

## Customization

### Modifying Props

Edit the `defaultProps` in `src/Root.tsx` to customize:

- `titleText` - The main title displayed
- `titleColor` - Color of the title text
- `backgroundColor` - Background color of the video

### Adding New Compositions

1. Create a new component in `src/`
2. Register it in `src/Root.tsx` using `<Composition>`
3. Set the desired `width`, `height`, `fps`, and `durationInFrames`

## Rendering Options

Render to specific format:

```bash
npx remotion render HelloWorld out/video.mp4 --codec=h264
npx remotion render HelloWorld out/video.webm --codec=vp8
npx remotion render HelloWorld out/video.mov --codec=prores
```

Render with custom resolution:

```bash
npx remotion render HelloWorld out/video.mp4 --scale=0.5
```

## Learn More

- [Remotion Documentation](https://www.remotion.dev/docs)
- [Remotion Examples](https://www.remotion.dev/docs/examples)
- [React Documentation](https://react.dev)

## License

MIT
