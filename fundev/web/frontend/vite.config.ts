import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { defineConfig, type Plugin } from 'vite';

function bundledLicenses(): Plugin {
  return {
    name: 'fundev-bundled-licenses',
    apply: 'build',
    generateBundle(_options, bundle) {
      const packages = new Map<string, string>();
      for (const chunk of Object.values(bundle)) {
        if (chunk.type !== 'chunk') continue;
        for (const [id, module] of Object.entries(chunk.modules)) {
          const filename = id.replace(/^\0/, '').replaceAll('\\', '/');
          const marker = '/node_modules/';
          const start = filename.lastIndexOf(marker);
          if (start < 0 || !module.renderedLength) continue;
          const directory = filename.slice(0, start + marker.length);
          const parts = filename.slice(directory.length).split('/');
          const packageName = parts[0].startsWith('@') ? parts.slice(0, 2).join('/') : parts[0];
          packages.set(directory + packageName, packageName);
        }
      }
      const licenses = Array.from(packages, ([directory, name]) => {
        const { version } = JSON.parse(readFileSync(join(directory, 'package.json'), 'utf8'));
        const notices = readdirSync(directory).filter((file) => /^(licen[sc]e|notice|copying)(?:\.(?:md|txt))?$/i.test(file));
        if (!notices.length) throw new Error(`Bundled package ${name} is missing a license notice`);
        return `${name}@${version}\n${notices.sort().map((file) =>
          readFileSync(join(directory, file), 'utf8').replaceAll('\r\n', '\n').trim(),
        ).join('\n\n')}`;
      }).sort();
      this.emitFile({ type: 'asset', fileName: 'THIRD-PARTY-LICENSES.txt', source: licenses.join('\n\n---\n\n') + '\n' });
    },
  };
}

export default defineConfig({
  base: './',
  esbuild: { legalComments: 'eof' },
  plugins: [bundledLicenses()],
});
