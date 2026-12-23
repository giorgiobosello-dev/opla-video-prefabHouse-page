import { defineConfig } from 'vite';
import fs from 'fs';
import path from 'path';

const manifest = JSON.parse(fs.readFileSync('./src/js/img-manifest.json', 'utf8'));
const STAGING = process.env.OPLA_STAGING === '1';

// ${PIC:name:alt} -> responsive <picture> (paths relative to each page)
function pictures() {
  return {
    name: 'opla-pictures',
    transformIndexHtml: {
      order: 'pre',
      handler(html, ctx) {
        const depth = path.relative(path.dirname(ctx.filename), process.cwd()).split(path.sep).filter(Boolean).length;
        const root = depth ? '../'.repeat(depth) : './';
        html = html.replace(/%ROBOTS%/g, STAGING ? 'noindex, nofollow' : 'index, follow');
        return html.replace(/\$\{PIC:([a-z0-9-]+):([^}]*)\}/g, (_, name, alt) => {
          const m = manifest[name]; if (!m) return '';
          const set = t => m.widths.map(w => `${root}img/${name}-${w}.${t} ${w}w`).join(', ');
          const big = m.widths[m.widths.length - 1];
          return `<picture><source type="image/avif" srcset="${set('avif')}" sizes="(max-width: 900px) 100vw, 60vw"><img src="${root}img/${name}-${big}.webp" srcset="${set('webp')}" sizes="(max-width: 900px) 100vw, 60vw" width="${m.w}" height="${m.h}" alt="${alt}" loading="lazy" decoding="async"></picture>`;
        });
      },
    },
  };
}

export default defineConfig({
  base: './',
  plugins: [pictures()],
  build: {
    outDir: 'dist', emptyOutDir: true, assetsInlineLimit: 0, chunkSizeWarningLimit: 900,
    rollupOptions: {
      input: { main: 'index.html', configuratore: 'configuratore/index.html', video: 'video/index.html', esperienza: 'esperienza/index.html' },
      output: {},
    },
  },
});
