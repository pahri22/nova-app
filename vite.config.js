import { defineConfig } from "vite";

// Minimal Vite config. The dev server runs on http://localhost:5173 by default.
// We talk to D-ID directly from the browser via the official SDK + Client Key,
// so there is NO proxy and NO CORS workaround needed here (see SHOWROOM_README.md).
export default defineConfig({
  server: {
    port: 5173,
    open: true,
  },
});
