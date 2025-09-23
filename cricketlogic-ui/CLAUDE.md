# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Vue.js 3 + TypeScript cricket analytics dashboard that connects to a FastAPI backend running on `http://localhost:8000`. The UI provides data exploration, SQL querying, AI agent interactions, and database view management for cricket data analysis.

## Development Commands

```bash
# Essential development workflow
npm run dev              # Start development server (http://localhost:5173)
npm run build           # Production build with type checking
npm run type-check      # TypeScript validation only
npm run lint            # ESLint with auto-fix
./start.sh              # Quick setup and dev server start

# Additional commands
npm run build-only      # Build without type checking
npm run preview         # Preview production build
```

## Architecture Overview

### Core Patterns
- **Vue 3 Composition API**: All components use `<script setup lang="ts">` pattern
- **Service Layer**: Centralized API integration in `src/services/api.ts`
- **Composables**: Business logic in `src/composables/useApi.ts` for reactive state management
- **Component-Based**: Modular architecture with reusable components

### Key Directories
```
src/
├── services/api.ts           # API service with TypeScript interfaces
├── composables/useApi.ts     # Reactive API state management
├── components/               # Reusable UI components
├── views/                    # Page-level components (Dashboard, Explorer, Agents, Views)
└── router/index.ts          # Vue Router configuration
```

### API Integration
The app requires a FastAPI backend on `localhost:8000` with these endpoints:
- `GET /health` - Health check
- `GET /info` - Database statistics
- `POST /query` - SQL execution
- `GET /views/predefined` - Available views
- `POST /ask` - AI agent queries

## Backend Dependencies

**Critical**: The backend must be running for full functionality:
1. CricketLogic FastAPI service on port 8000
2. Cricket data ingested into DuckDB database
3. DSPy agents configured for AI features

Environment configuration in `.env`:
```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
VITE_HEALTH_CHECK_INTERVAL=30000
```

## Component Architecture

### Layout System
- `DashboardLayout.vue`: Main layout with sidebar navigation, theme toggle, and connection status
- Navigation: Dashboard, Explorer (SQL queries), Agents (AI chat), Views (database views)

### Data Flow Patterns
- **Dashboard**: Real-time stats loading via `useApi` composable
- **Explorer**: Dynamic schema loading and SQL query execution
- **Agents**: Dual AI agents (Query + View Creator) with chat interface
- **Views**: Predefined and custom view management

### State Management
- **Minimal Pinia**: Only basic stores, prefer composables
- **useApi Composable**: Centralized API state (loading, errors, connection status)
- **Local Component State**: Vue 3 reactivity for component-specific data

## Styling & UI

### CSS Architecture
- **Tailwind CSS 4**: Latest version with custom configuration
- **Dark Mode**: Class-based switching with system preference detection
- **Custom Components**: Button variants and surface color utilities in `src/assets/main.css`
- **Design System**: Consistent color palette (primary, secondary, surface levels)

### Key CSS Features
- Z-index management for modals and overlays
- Text contrast fixes for light/dark modes
- Responsive design with mobile-first approach

## TypeScript Configuration

- **Multi-config setup**: Separate configs for app and Node environments
- **Full Type Safety**: Complete interfaces for API responses
- **Vue Components**: TypeScript integration with Composition API

## Common Development Tasks

### Adding New Views
1. Create component in `src/views/`
2. Add route in `src/router/index.ts`
3. Update navigation in `DashboardLayout.vue`

### API Integration
- Use existing `apiService` from `src/services/api.ts`
- Add new methods with proper TypeScript interfaces
- Handle errors via `useApi` composable for consistent UX

### Styling Components
- Follow existing Tailwind patterns
- Use surface color utilities for consistent theming
- Test in both light and dark modes