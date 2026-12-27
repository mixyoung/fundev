import semantics from '../../../../data/design/semantics.json';
export const designRules = semantics;

import type { Run } from '../workflow';
import type { Page } from '../layouts/navigation';
export type Reference = {
  slug: string;
  name: string;
  rationale: string;
  source: string;
  signals: string[];
  cautions: string[];
  fit_product_types: string[];
  fit_industries: string[];
  fit_styles: string[];
  fit_frontends: string[];
  priority: number;
};
export type Colors = Record<keyof typeof designRules.colors, string>;
export const rowSpacing = (density: keyof typeof designRules.density) => designRules.density[density].row;
export const densityLabels = Object.fromEntries(
  Object.entries(designRules.density).map(([k, v]) => [k, v.label]),
);
export type Font = {
  name: string;
  heading_font: string;
  body_font: string;
  accent_font: string;
  best_for: string;
};
export type Library = {
  references: Reference[];
  colors: (Colors & { name: string })[];
  typography: Font[];
  layouts: { name: string; description: string; structure: string; responsive: string }[];
  styles: { name: string; keywords: string; accessibility: string; best_for: string }[];
  components: {
    name: string;
    description: string;
    props: string;
    accessibility: string;
    responsive: string;
  }[];
};
export type DesignData = {
  name: string;
  version: string;
  platform: string;
  frontend: string;
  domain: string;
  prefix: string;
  enabled: boolean;
  initialized: boolean;
  revision: string;
  files: Record<string, string>;
  rules: string[];
  parts: {
    key: string;
    name: string;
    file: string;
    digest?: string;
    package: string;
    dependencies: Record<string, string>;
    states: string[];
    stories: Record<string, string>;
    props: string[];
  }[];
  stack: { path: string; packages: Record<string, string> }[];
  reference: string;
  locks: {
    primary_library?: { name?: string };
    icon_system?: string;
    typography_preset?: { body?: string };
    color_palette?: { primary?: string };
  };
  history?: { id: string; screen: string; created: string; reference: string; status: string }[];
  current?: { selection?: Selection; id?: string };
  library: Library;
};
export const products = {
  dashboard: '桌面 / 数据工作台',
  saas: '协作软件',
  landing: '官网与落地页',
  content: '内容阅读',
  ecommerce: '电商与交易',
  general: '其他产品',
};
export const purposes = designRules.intents;
export const states = {
  normal: '正常',
  loading: '加载中',
  empty: '空数据',
  error: '失败',
  conflict: '冲突',
  long: '长文本',
  disabled: '禁用',
};
export const styles: Record<string, string> = {
  Glassmorphism: '玻璃质感',
  Neumorphism: '柔和浮雕',
  Brutalism: '粗线条',
  Minimalism: '极简',
  'Dark Mode': '深色',
  'Bento Grid': '分块卡片',
  'Aurora Gradient': '光晕渐变',
  'Flat Design': '扁平',
  Claymorphism: '立体圆角',
};
export const swatchNames = [
  '海洋蓝',
  '翡翠绿',
  '皇家紫',
  '落日橙',
  '玫瑰粉',
  '岩灰',
  '暗夜荧光',
  '金色',
  '柔和粉彩',
  '深色珊瑚',
];
export type Selection = {
  component?: string;
  figma?: string;
  product: keyof typeof products;
  intent: keyof typeof purposes;
  screen: string;
  audience: string;
  notes: string;
  reference: string;
  palette: string;
  font: string;
  layout: string;
  style: string;
  density: keyof typeof designRules.density;
  radius: number;
  overrides: Partial<Colors>;
};
export type Sample = keyof typeof states;
export type Drafts = { a: Selection; b: Selection; active: 'a' | 'b'; sample: Sample; revision: string };
export type Props = {
  dir: string;
  page: Page;
  go: (p: Page) => void;
  readOnly: boolean;
  run?: Run;
  refresh: () => void;
  drafts?: Drafts;
  setDrafts: (d?: Drafts) => void;
};
export function recommend(c: DesignData, product: string, intent: string) {
  const tech = c.frontend.split('-')[0];
  const framework =
    (
      { next: 'react', nextjs: 'react', nuxt: 'vue', tauri: 'desktop', electron: 'desktop' } as Record<
        string,
        string
      >
    )[tech] || tech;
  const style =
    { operate: 'professional', read: 'minimal', persuade: 'modern', experience: 'playful' }[intent] ||
    'modern';
  return c.library.references
    .map((r) => {
      const used = r.fit_product_types.includes(product);
      const match =
        r.fit_frontends.includes(framework) ||
        r.fit_frontends.includes(c.platform === 'desktop' ? 'desktop' : framework);
      const industry = !!c.domain && r.fit_industries.includes(c.domain);
      const reasons = [
        used ? '产品类型' : '',
        match ? '技术栈' : '',
        r.fit_styles.includes(style) ? '页面用途' : '',
        industry ? '业务领域' : '',
      ].filter(Boolean);
      return {
        ref: r,
        exact: used && match,
        reasons,
        score:
          (used ? 40 : 0) +
          (match ? 30 : 0) +
          (industry ? 10 : 0) +
          (r.fit_styles.includes(style) ? 12 : 0) +
          r.priority,
      };
    })
    .sort((a, b) => b.score - a.score);
}
export function initialize(c: DesignData): Drafts {
  const product = c.platform === 'desktop' ? 'dashboard' : 'general';
  const ranked = recommend(c, product, 'operate');
  const base: Selection = {
    product,
    intent: 'operate',
    screen: '工作台',
    audience: '项目使用者',
    notes: '',
    reference: c.reference || ranked[0].ref.slug,
    layout: 'Master Detail',
    palette: c.library.colors[0].name,
    font: 'SaaS Clean',
    density: 'comfortable',
    radius: 8,
    style: 'Minimalism',
    overrides: {},
  };
  const a = { ...base, ...c.current?.selection };
  return {
    a,
    b: {
      ...a,
      overrides: {},
      reference: ranked.find((x) => x.ref.slug !== a.reference)?.ref.slug || a.reference,
      palette: 'Slate Gray',
      density: 'compact',
      font: 'Developer UI',
      radius: 4,
    },
    active: 'a',
    sample: 'normal',
    revision: c.revision,
  };
}
export function resolveColors(c: DesignData, s: Selection) {
  const palette = c.library.colors.find((p) => p.name === s.palette) || c.library.colors[0];
  const dark = s.style === designRules.darkStyle ? designRules.darkOverrides : {};
  return { ...palette, ...dark, ...s.overrides };
}
function luminance(hex: string) {
  const [r, g, b] = [1, 3, 5]
    .map((index) => parseInt(hex.slice(index, index + 2), 16) / 255)
    .map((x) => (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4));
  return r * 0.2126 + g * 0.7152 + b * 0.0722;
}
export function ratio(a: string, b: string) {
  const x = luminance(a),
    y = luminance(b);
  return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
}
export const ink = (color: string) =>
  ratio(color, '#ffffff') >= ratio(color, '#000000') ? '#ffffff' : '#000000';
export const fontAvailable = (name: string) => {
  const ctx = document.createElement('canvas').getContext('2d');
  if (!ctx || !name) return false;
  return ['serif', 'monospace'].some((fallback) => {
    const measure = (font: string) => {
      ctx.font = '36px ' + font;
      return ctx.measureText('MFiWgTo 127.').width;
    };
    return measure('"' + name + '", ' + fallback) !== measure(fallback);
  });
};
