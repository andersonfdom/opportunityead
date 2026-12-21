import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const apiOrigin = new URL(env.API_INTERNAL_URL || "http://127.0.0.1:8000")
    .origin;
  return {
    plugins: [react()],
    server: {
      port: 5173,
      strictPort: true,
      proxy: {
        "/api": { target: apiOrigin, changeOrigin: true },
      },
    },
    preview: {
      port: 4173,
      strictPort: true,
    },
    build: { manifest: true },
  };
});
