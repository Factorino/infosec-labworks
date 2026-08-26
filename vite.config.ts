import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

// The infosec backend (FastAPI) exposes its routes at the root (/auth, /users,
// /sessions). In development we proxy "/api/*" to it and strip the prefix so
// the browser talks to a same-origin URL and CORS never gets in the way.
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { "@": path.resolve(__dirname, "./src") },
  },
  server: {
    host: true,
    port: 5173,
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/api/, ""),
      },
    },
  },
});
