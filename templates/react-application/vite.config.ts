import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
  plugins: [react(), tailwindcss()],
  // No @types/node in this app: the URL pathname is the absolute src path (Linux containers).
  resolve: { alias: { '@': decodeURIComponent(new URL('./src', import.meta.url).pathname) } },
});
