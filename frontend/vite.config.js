import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Port 3000 matches FRONTEND_ORIGIN in backend/.env.example (CORS).
export default defineConfig({
  plugins: [react()],
  server: { port: 3000 },
});
