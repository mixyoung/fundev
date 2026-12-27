import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  designRules,
  rowSpacing,
  type DesignData,
  initialize,
  ratio,
  ink,
  recommend,
  resolveColors,
} from '../src/design/model';
import { navigation, pages } from '../src/layouts/navigation';
const data = {
  platform: 'desktop',
  frontend: 'react-vite',
  domain: 'developer',
  revision: 'abc',
  library: {
    references: [
      {
        slug: 'other',
        fit_product_types: ['landing'],
        fit_frontends: ['react'],
        fit_industries: [],
        fit_styles: [],
        priority: 10,
      },
      {
        slug: 'match',
        fit_product_types: ['dashboard'],
        fit_frontends: ['desktop'],
        fit_industries: ['developer'],
        fit_styles: ['professional'],
        priority: 1,
      },
    ],
    colors: [{ name: 'Ocean Blue', primary: '#3B82F6', text: '#111827' }],
  },
} as unknown as DesignData;
test('design navigation groups seven distinct entries without shadowing other pages', () => {
  assert.deepEqual(
    navigation.find(([name]) => name === '设计与体验')?.[1].map(([id]) => id),
    ['design', 'inspiration', 'palette', 'components', 'compare', 'annotations', 'uiReview'],
  );
  assert.equal(pages.length, new Set(pages.map(([id]) => id)).size);
});
test('match project context before popularity, label fallback and isolate alternatives', () => {
  assert.equal(recommend(data, 'dashboard', 'operate')[0].ref.slug, 'match');
  assert.ok(recommend(data, 'general', 'read').every((x) => !x.exact));
  const d = initialize(data);
  assert.notEqual(d.a.reference, d.b.reference);
  assert.deepEqual(d.a.overrides, {});
  d.b.overrides.text = '#334155';
  assert.equal(resolveColors(data, d.a).text, '#111827');
  assert.equal(resolveColors(data, d.b).text, '#334155');
  assert.equal(resolveColors(data, { ...d.a, style: 'Dark Mode' }).background, '#101820');
});
test('contrast and button foreground are derived from actual colors', () => {
  assert.equal(ratio('#ffffff', '#000000'), 21);
  assert.equal(ink('#3B82F6'), '#000000');
  assert.equal(ink('#111827'), '#ffffff');
  assert.equal(ratio('#333333', '#333333'), 1);
});

test('the Web consumes the same design settings as Python and the export formats', () => {
  for (const density of ['compact', 'comfortable'] as const) {
    assert.equal(rowSpacing(density), designRules.density[density].row);
  }
  const selection = initialize(data).a;
  const dark = { ...selection, style: designRules.darkStyle };
  assert.deepEqual(resolveColors(data, dark), { ...data.library.colors[0], ...designRules.darkOverrides });
  const primary = '#222222';
  assert.equal(resolveColors(data, { ...dark, overrides: { primary } }).primary, primary);
  assert.equal(ratio('#3B82F6', '#FFFFFF') < designRules.minTextContrast, true);
});
