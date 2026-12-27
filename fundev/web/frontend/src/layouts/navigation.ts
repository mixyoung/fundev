import {
  ClipboardList,
  Download,
  FileText,
  History,
  LayoutDashboard,
  Play,
  ScanLine,
  Terminal,
  Users,
  SlidersHorizontal,
  PanelsTopLeft,
  Palette,
  Component,
  Columns2,
  BookOpen,
  ListChecks,
} from 'lucide-react';

export const navigation = [
  [
    '工作区',
    [
      ['overview', '工作流概览', LayoutDashboard],
      ['history', '运行历史', History],
      ['documents', '文档审阅', FileText],
    ],
  ],
  [
    '设计与体验',
    [
      ['design', '设计系统', PanelsTopLeft],
      ['inspiration', '设计灵感库', BookOpen],
      ['palette', '配色与字体', Palette],
      ['components', '布局与组件', Component],
      ['compare', '设计方案对比', Columns2],
      ['annotations', '截图批注', ScanLine],
      ['uiReview', 'UI 设计审查', ListChecks],
    ],
  ],
  [
    '研发与交付',
    [
      ['execute', '执行工作流', Play],
      ['experts', '专家团队', Users],
      ['delivery', '交付与审查', Download],
      ['parking', '未决事项', ClipboardList],
    ],
  ],
  [
    '项目与环境',
    [
      ['settings', '项目配置', SlidersHorizontal],
      ['hosts', '宿主生态', Terminal],
    ],
  ],
] as const;
export type Entry = (typeof navigation)[number][1][number];
export type Page = Entry[0];
export const pages: readonly Entry[] = navigation.flatMap<Entry>(([, items]) => items);
