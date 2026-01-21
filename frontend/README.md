# AEO App Frontend

Modern React frontend for the Answer Engine Optimization platform.

## Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool & dev server
- **Tailwind CSS** - Styling
- **React Router** - Navigation
- **Recharts** - Data visualization
- **Lucide React** - Icons
- **Axios** - API client

## Quick Start

### Install Dependencies

```bash
npm install
```

### Configure Environment

```bash
cp .env.example .env
# Edit .env if needed (default API URL is http://localhost:8000/api/v1)
```

### Run Development Server

```bash
npm run dev
```

Frontend runs at http://localhost:3000

### Build for Production

```bash
npm run build
```

Built files will be in `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   └── Layout.tsx          # App layout with sidebar
│   ├── pages/
│   │   ├── Dashboard.tsx       # Home page
│   │   ├── Scanner.tsx         # Brand scan form
│   │   ├── Results.tsx         # Scan results display
│   │   └── Monitoring.tsx      # Trends & monitoring
│   ├── services/
│   │   └── api.ts              # API client & types
│   ├── App.tsx                 # Main app component
│   ├── main.tsx                # Entry point
│   └── index.css               # Global styles
├── index.html                  # HTML template
├── vite.config.ts              # Vite configuration
├── tailwind.config.js          # Tailwind configuration
├── tsconfig.json               # TypeScript configuration
└── package.json                # Dependencies
```

## Features

### Dashboard
- Overview of AEO platform features
- Quick access to scanner
- Getting started guide

### Scanner
- **Quick Scan**: Basic visibility check (30 seconds)
- **Full Scan**: Complete AEO analysis (2-3 minutes)
- Brand information form
- Category management
- Competitor tracking

### Results
- **Visibility Score**: 0-100 score with engine breakdown
- **Gap Analysis**: Identified AEO gaps with fixes
- **Generated Content**: AI-optimized content pieces
- **Product Optimizations**: SKU-level recommendations
- **Competitor Analysis**: Competitive intelligence

### Monitoring
- Visibility trend charts
- Historical score tracking
- Alerts for significant changes
- Time range selection (7/30/90 days)

## API Integration

The frontend communicates with the FastAPI backend via REST API:

- **POST /api/v1/scan** - Run full brand scan
- **POST /api/v1/quick-scan** - Run quick visibility check
- **GET /api/v1/visibility/{brand}** - Get visibility dashboard
- **GET /api/v1/visibility/{brand}/trend** - Get trend data
- **GET /api/v1/visibility/{brand}/alerts** - Get alerts

## Development

### Code Style

- TypeScript strict mode enabled
- ESLint for linting
- Functional components with hooks
- Tailwind for all styling (no inline styles)

### Adding New Pages

1. Create component in `src/pages/`
2. Add route in `src/App.tsx`
3. Add navigation link in `src/components/Layout.tsx`

### API Changes

Update types and methods in `src/services/api.ts`

## Deployment

### Option 1: Static Hosting

Build and deploy `dist/` to:
- Vercel
- Netlify
- Cloudflare Pages
- GitHub Pages

```bash
npm run build
# Deploy dist/ folder
```

### Option 2: With Backend

Serve frontend from FastAPI:

```python
from fastapi.staticfiles import StaticFiles

app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="frontend")
```

## Environment Variables

```bash
# .env
VITE_API_URL=http://localhost:8000/api/v1
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Performance

- Code splitting via Vite
- Lazy loading for routes
- Optimized bundle size
- Fast refresh in development

## Troubleshooting

### Port Already in Use

Change port in `vite.config.ts`:

```ts
server: {
  port: 3001,
}
```

### API Connection Issues

1. Check backend is running on port 8000
2. Verify VITE_API_URL in .env
3. Check browser console for CORS errors

### Build Fails

```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

## License

MIT
