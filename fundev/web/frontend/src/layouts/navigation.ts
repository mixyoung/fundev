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
} from 'lucide-react';
export const pages = [
  ['overview', '工作流概览', LayoutDashboard],
  ['history', '运行历史', History],
  ['documents', '待审文档', FileText],
  ['execute', '执行工作流', Play],
  ['experts', '专家团队', Users],
  ['delivery', '交付与审查', Download],
  ['parking', '未决事项', ClipboardList],
  ['annotations', '截图批注', ScanLine],
  ['settings', '项目配置', SlidersHorizontal],
  ['hosts', '宿主生态', Terminal],
] as const;
export type Page = (typeof pages)[number][0];
