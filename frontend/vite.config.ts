import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const port = Number(process.env.PORT ?? 5173);
const program = process.env.SANSTOK_ADDRESS ?? "http://127.0.0.1:8108";

export default defineConfig({
  plugins: [react()],
  // Two servers may run side by side, each with a store of its own.
  cacheDir: `node_modules/.vite/${port}`,
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
  // During development the program answers through this server, so the page needs no other address.
  // HMR=off: pages stay as they are while someone else changes files.
  server: { port, strictPort: true, hmr: process.env.HMR !== "off", proxy: { "/api": program } },
  // `sanstok serve` hands out this folder.
  build: { outDir: "../src/sanstok/site", emptyOutDir: true, target: "es2023", assetsInlineLimit: 0 },
  test: { environment: "jsdom", include: ["src/**/*.test.{ts,tsx}"] },
});
