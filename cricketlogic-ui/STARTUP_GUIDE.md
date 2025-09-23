# CricketLogic UI - Startup Guide

## Prerequisites

1. **Backend Service**: The CricketLogic FastAPI backend must be running on `http://localhost:8000`
2. **Node.js**: Version 20.19.0+ or 22.12.0+
3. **Data**: Ensure cricket data has been ingested into the backend database

## Quick Start

### Option 1: Using the Start Script (Recommended)
```bash
./start.sh
```

### Option 2: Manual Start
```bash
npm install
npm run dev
```

## Backend API Dependencies

The UI requires the following backend endpoints to be functional:

### Health & Info
- `GET /health` - Health check
- `GET /info` - Database information and stats

### Data Access
- `GET /tables` - List available tables
- `GET /schema/{table_name}` - Get table schema
- `GET /views` - List all views
- `GET /views/predefined` - List predefined views with descriptions
- `GET /views/{view_name}` - Get view definition

### Query & AI
- `POST /query` - Execute SQL queries
- `POST /ask` - Natural language AI agent queries
- `POST /views` - Create custom views
- `POST /views/natural-language` - Create views from natural language

## Environment Configuration

Create/edit `.env` file with:

```bash
# API Configuration
VITE_API_BASE_URL=http://localhost:8000

# Development settings
VITE_API_TIMEOUT=30000
VITE_HEALTH_CHECK_INTERVAL=30000

# Feature flags
VITE_ENABLE_DEBUG=true
```

## Features Available

### 1. Dashboard (`http://localhost:5173/`)
- **Real-time Stats**: Total matches, players, deliveries
- **Data Visualizations**: Match type distribution, top venues
- **API Status Monitoring**: Connection health indicator
- **Quick Navigation**: Links to all major sections

### 2. Data Explorer (`http://localhost:5173/explorer`)
- **SQL Query Interface**: Full-featured query editor
- **Real-time Execution**: Direct connection to backend database
- **Schema Browser**: Interactive database schema exploration
- **Predefined Views**: Quick access to common analytics views
- **Sample Queries**: Starter queries for common use cases

### 3. AI Agents (`http://localhost:5173/agents`)
- **Query Agent**: Natural language to SQL conversion
- **View Creator**: Generate custom views from descriptions
- **Chat Interface**: Conversational interaction with AI
- **SQL Generation**: Automatic query generation and execution

### 4. Views Manager (`http://localhost:5173/views`)
- **Predefined Views**: Browse built-in analytical views
- **Custom Views**: Create, edit, and manage custom views
- **Natural Language Creation**: AI-powered view generation
- **SQL Editor**: Manual view creation with syntax support

## Troubleshooting

### Backend Connection Issues

1. **Check Backend Status**:
   ```bash
   curl http://localhost:8000/health
   ```

2. **Verify API Base URL**: Check `.env` file configuration

3. **CORS Issues**: Ensure backend allows requests from `http://localhost:5173`

### Common Error Messages

- **"API Disconnected"**: Backend service not running or unreachable
- **"Query execution failed"**: SQL syntax error or database connection issue
- **"Failed to load schema"**: Database table access permissions or structure issues
- **"AI agent not available"**: DSPy agents not configured in backend

### Performance Considerations

- **Large Datasets**: Query results are paginated (50 rows per page)
- **Complex Queries**: Timeout set to 30 seconds
- **Real-time Updates**: Dashboard refreshes every 30 seconds

## Development Commands

```bash
# Start development server
npm run dev

# Type checking
npm run type-check

# Build for production
npm run build

# Preview production build
npm run preview

# Linting
npm run lint
```

## API Integration Details

### Error Handling
- Automatic fallback data when API is unavailable
- User-friendly error messages
- Retry logic for failed requests

### Data Flow
1. **Dashboard**: Loads stats and chart data on mount
2. **Explorer**: Schema loaded on mount, queries executed on demand
3. **Agents**: Real-time interaction with backend AI services
4. **Views**: Predefined views loaded on mount, custom views stored locally + backend

### Security
- API timeout protection (30 seconds)
- Input validation for SQL queries
- Error message sanitization

## Browser Compatibility

- **Supported**: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- **Features**: ES2020, CSS Grid, Flexbox
- **Responsive**: Mobile-friendly design (320px+)

## Support

For issues or questions:
1. Check browser console for detailed error messages
2. Verify backend API connectivity
3. Review this startup guide
4. Check CricketLogic backend logs