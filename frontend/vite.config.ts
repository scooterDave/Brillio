import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The dev server forwards /api to FastAPI, so the browser sees one origin and no CORS setup is needed.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
