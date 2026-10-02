# NetAssure Frontend

This directory contains the user interface for NetAssure.

## Tech Stack

The frontend is built as a Single Page Application (SPA) utilizing:
- **React 18**
- **TypeScript**
- **Vite** (Build tool & dev server)
- **Tailwind CSS** (Styling)
- **shadcn/ui** & **Radix UI** (Component primitives)
- **React Router** (Routing)
- **TanStack Query** (Data fetching & state caching)
- **Tabler Icons** (Iconography)

## Structure

- **`src/components/`**: Reusable React components and main views (e.g., `UploadScreen.tsx`, `AuditComplianceView.tsx`, `LearningQueueView.tsx`).
- **`src/components/ui/`**: Generic UI building blocks (buttons, badges, inputs).
- **`src/lib/`**: Utility functions (e.g., `utils.ts` for Tailwind class merging).
- **`src/App.tsx`**: Main application entry point and routing configuration.

## Key Workflows

1. **Configuration Upload**: Allows secure upload or pasting of raw device configurations. Uploads are strictly validated (UTF-8, size limits) before hitting the backend.
2. **Evidence Inspector**: The UI enables clicking into specific compliance evaluations to view exactly which lines of the configuration triggered the verdict.
3. **Unknown Syntax Queue**: Human-in-the-Loop review queue. Displays AI mapping proposals (augmented with RAG) for unrecognized vendor syntax, requiring Administrator approval.

## Setup & Development

Make sure you have Node.js installed.

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm run dev
   ```
   The application will run locally, usually at `http://localhost:5173`. The Vite config is set up to proxy API requests to the backend at `http://127.0.0.1:8000`.

## Building for Production

To create a highly optimized production build:

```bash
npm run build
```
The compiled assets will be placed in `dist/`.
