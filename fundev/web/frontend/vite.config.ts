import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { defineConfig, type Plugin } from 'vite';

// The published packages omit their repository-level notices. Match both name
// and version, and validate the upstream bytes even on CRLF checkouts.
const astryx = ['astryx.txt', 'a6855be541fc8f446acd1bc4f2f8efce1ace6dce71dba32fcd8da553ee54b473'] as const;
const pinned = new Map<string, readonly [string, string]>([
  ['@astryxdesign/core@0.7.33', astryx],
  ['@astryxdesign/theme-neutral@0.7.33', astryx],
  [
    '@stylexjs/stylex@0.19.2',
    ['stylex.txt', 'da6d3703ed11cbe42bd212c725957c98da23cbff1998c05fa4b3d976d1a58e93'],
  ],
]);

function notice(path: string, hash?: string) {
  const contents = readFileSync(path, 'utf8').replaceAll('\r\n', '\n');
  if (!contents.trim() || (hash && createHash('sha256').update(contents).digest('hex') !== hash)) {
    throw new Error('Invalid license notice: ' + path);
  }
  return contents.trim();
}

function bundledLicenses(): Plugin {
  return {
    name: 'fundev-bundled-licenses',
    apply: 'build',
    generateBundle(_options, bundle) {
      const packages = new Map<string, string>();
      // These also distribute CSS and fonts, regardless of JS tree shaking.
      for (const name of ['@astryxdesign/core', '@astryxdesign/theme-neutral', '@stylexjs/stylex']) {
        packages.set(join(__dirname, 'node_modules', name).replaceAll('\\', '/'), name);
      }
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
        const id = name + '@' + version;
        const files = readdirSync(directory).filter((file) =>
          /^(licen[sc]e|notice|copying)(?:\.(?:md|txt))?$/i.test(file),
        );
        const source = pinned.get(id);
        const texts = files.sort().map((file) => notice(join(directory, file)));
        if (source) texts.push(notice(join(__dirname, 'licenses', source[0]), source[1]));
        if (!texts.length) throw new Error('Missing license notice for ' + id);
        if (name === '@astryxdesign/theme-neutral') {
          texts.push(
            'Figtree\n' +
              notice(
                join(directory, 'fonts/figtree.LICENSE.txt'),
                'ee23e6c84000126692e112ff067b456470493349f993ceaa8b4d3766dd6fad5d',
              ),
          );
        }
        return id + '\n' + texts.join('\n\n');
      }).sort();
      this.emitFile({
        type: 'asset',
        fileName: 'THIRD-PARTY-LICENSES.txt',
        source: licenses.join('\n\n---\n\n') + '\n',
      });
    },
  };
}

export default defineConfig({
  base: './',
  esbuild: { legalComments: 'eof' },
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          const path = id.replaceAll('\\', '/');
          if (/node_modules\/(react|react-dom|scheduler)\//.test(path)) return 'react-runtime';
          if (/node_modules\/(@formatjs|intl-messageformat|lucide-react)\//.test(path)) return 'icons-intl';
          if (path.includes('/i18n/generated-locales/')) return 'icons-intl';
          if (path.endsWith('/core/dist/utils/selectionLock.js')) return 'interaction';
          if (/astryxdesign\/core\/dist\/(motion|gestures|keyboard)\//.test(path)) return 'interaction';
        },
      },
    },
  },
  plugins: [bundledLicenses()],
});
