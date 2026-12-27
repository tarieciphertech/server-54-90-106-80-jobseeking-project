import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// The production frontend uses its own custom domain, so assets resolve from /.
export default defineConfig({ plugins: [react()], base: '/' });
