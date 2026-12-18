import { copyFileSync, mkdirSync } from 'node:fs';
import { resolve } from 'node:path';

const distDir = resolve('dist');
mkdirSync(distDir, { recursive: true });
for (const file of ['base.css', 'tokens.css', 'theme.css']) {
  copyFileSync(resolve('src/styles', file), resolve(distDir, file));
}
