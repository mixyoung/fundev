import { ArrowDown } from 'lucide-react';
import Image from 'next/image';
import { HOST_COUNT, HOSTS } from '@/lib/constants';
import { assetPath, type SiteLocale } from '@/lib/site-locale';
import styles from './HeroSection.module.css';

const HOST_ICON_MAP: Record<string, string> = {
  'Claude': '/hosts/claude-code.ico',
  'Claude Code': '/hosts/claude-code.ico',
  'Codex': '/hosts/codex-cli.png',
  'Codex CLI': '/hosts/codex-cli.png',
  'Antigravity': '/hosts/antigravity.png',
  'Antigravity CLI': '/hosts/antigravity.png',
  'GitHub Copilot（VS Code）': '/hosts/copilot-cli.png',
  'TRAE Work': '/hosts/trae.png',
  'Gemini CLI': '/hosts/gemini-cli.png',
  'Grok Build TUI': '/hosts/cursor.ico',
  'Grok Build（原 Cursor）': '/hosts/cursor.ico',
  'DeepSeek Harness': '/hosts/deepseek-harness.png',
  'Devin Desktop': '/hosts/windsurf.ico',
  'Copilot CLI': '/hosts/copilot-cli.png',
  'Trae': '/hosts/trae.png',
  'Kiro CLI': '/hosts/kiro.ico',
  'Kiro': '/hosts/kiro.ico',
  'Cline': '/hosts/cline.png',
  'OpenCode': '/hosts/opencode.ico',
  'Qoder CLI': '/hosts/qoder.png',
  'Qoder': '/hosts/qoder.png',
  'CodeBuddy CLI': '/hosts/codebuddy.png',
  'CodeBuddy': '/hosts/codebuddy.png',
};

const HOST_URLS: Record<string, string> = {
  'Qoder CN': 'https://docs.qoder.cn/user-guide/skills',
  'Kimi Code Desktop': 'https://www.kimi.com/code/docs/kimi-code-desktop/settings-and-extensions.html',
  'JetBrains AI': 'https://www.jetbrains.com/help/ai-assistant/agent-skills.html',
  'Junie CLI': 'https://junie.jetbrains.com/docs/agent-skills.html',
  'MiniMax Code': 'https://github.com/MiniMax-AI/minimax-code',
  'Pi': 'https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md',
  'Warp': 'https://docs.warp.dev/agents/capabilities/skills/',
  'GitHub Copilot App': 'https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app',
  'Claude': 'https://claude.ai',
  'Claude Code': 'https://code.claude.com',
  'Codex': 'https://openai.com/index/introducing-codex/',
  'Codex CLI': 'https://openai.com/index/introducing-codex/',
  'Droid CLI': 'https://docs.factory.ai/reference/cli-reference',
  'CodeBuddyCN': 'https://codebuddy.ai',
  'Kimi Code': 'https://www.kimi.com/code/docs/en/kimi-cli.html',
  'Qwen Code': 'https://qwenlm.github.io/qwen-code-docs/en/',
  'Antigravity': 'https://antigravity.google/',
  'Antigravity CLI': 'https://antigravity.google/docs/cli/getting-started/',
  'GitHub Copilot（VS Code）': 'https://code.visualstudio.com/docs/agent-customization/agent-skills',
  'ZCode': 'https://zcode.z.ai/',
  'WorkBuddy': 'https://www.codebuddy.cn/docs/workbuddy/Plugins',
  'Gemini CLI': 'https://github.com/google-gemini/gemini-cli',
  'Grok Build TUI': 'https://grok.com',
  'Grok Build（原 Cursor）': 'https://grok.com',
  'DeepSeek Harness': 'https://github.com/deepseek-ai/deepseek-harness',
  'Devin Desktop': 'https://windsurf.com',
  'Copilot CLI': 'https://github.com/features/copilot',
  'Trae': 'https://trae.ai',
  'TRAE CN': 'https://www.trae.cn',
  'TRAE Work': 'https://trae.ai',
  'Trae SOLOCN': 'https://trae.ai',
  'Kiro CLI': 'https://kiro.dev',
  'Kiro': 'https://kiro.dev',
  'Cline': 'https://cline.bot',
  'OpenCode': 'https://opencode.ai',
  'Qoder CLI': 'https://qoder.ai',
  'Qoder': 'https://qoder.ai',
  'CodeBuddy CLI': 'https://codebuddy.ai',
  'CodeBuddy': 'https://codebuddy.ai',
};

function HostLogo({ name }: { name: string }) {
  const iconSrc = HOST_ICON_MAP[name];
  const url = HOST_URLS[name];
  const initial = name.trim().charAt(0).toUpperCase();
  const content = (
    <>
      <span className={styles.hostIcon} aria-hidden="true">
        {iconSrc ? (
          <Image src={assetPath(iconSrc)} alt="" width={18} height={18} className="h-[18px] w-[18px] rounded object-contain" unoptimized />
        ) : (
          <span className="font-mono text-xs font-semibold text-accent-blue">{initial}</span>
        )}
      </span>
      <span>{name}</span>
    </>
  );
  if (url) {
    return <a className={styles.hostChip} href={url} target="_blank" rel="noopener noreferrer">{content}</a>;
  }
  return <span className={styles.hostChip}>{content}</span>;
}

const COPY = {
  zh: { hosts: `${HOST_COUNT} 个公开接入项`, all: '查看完整宿主矩阵', scroll: '受支持的宿主列表，可横向滚动' },
  en: { hosts: `${HOST_COUNT} host integrations`, all: 'View full host matrix', scroll: 'Supported hosts, scroll horizontally' },
} as const;

export function HostMarquee({ locale = 'zh' }: { locale?: SiteLocale }) {
  const copy = COPY[locale];

  return (
    <section className={styles.hostStrip} aria-labelledby="host-strip-title">
      <div className={styles.hostStripHeader}>
        <h2 id="host-strip-title">{copy.hosts}</h2>
        <a href="#host-directory">
          {copy.all}<ArrowDown size={13} aria-hidden="true" />
        </a>
      </div>
      <div className={styles.hostScroll} role="region" aria-label={copy.scroll} tabIndex={0}>
        <ul className={styles.hostList}>
          {HOSTS.filter((host) => host.group !== 'legacy' && host.group !== 'manual').map((host) => <li key={host.name}><HostLogo name={host.name} /></li>)}
        </ul>
      </div>
    </section>
  );
}
