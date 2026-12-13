import Image from 'next/image';
import { assetPath, type SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

export function SocialProofBand({ locale }: { locale: SiteLocale }) {
  const zh = locale === 'zh';
  const checks = zh ? [
    ['确认方案', '核心文档未通过确认，受管流程不能进入开发规格。方案变更后，重新检查当前版本的确认记录。'],
    ['体验预览', '标准 UI 项目要有运行证据。界面不合适就提出修改，再试一次，确认后继续联调。'],
    ['检查质量', '未达到适用的质量要求，就修正问题并重新验证。最后由你核对业务结果。'],
  ] : [
    ['Approve the plan', 'Managed work requires approval before specification. When the design changes, check approval against the current documents.'],
    ['Try the preview', 'Standard UI work needs a running preview. Ask for revisions, try it again and approve it before integration proceeds.'],
    ['Check quality', 'Resolve failed checks and rerun verification. You decide whether the result meets the agreed requirements.'],
  ];
  return (
    <section className={styles.section} id="enforcement" aria-labelledby="enforcement-title">
      <div className={styles.shell}>
        <div className={styles.sectionHeader}>
          <h2 id="enforcement-title" className="text-3xl font-semibold sm:text-4xl">{zh ? '该确认的先确认，该验证的再放行' : 'Approve what matters. Verify before moving forward.'}</h2>
          <p className="text-text-secondary">{zh ? '技能和项目规则引导 AI。核心程序检查阶段和成果，工具调用限制取决于宿主与插件配置。' : 'Skills and project rules guide AI. Core checks stages and artifacts. Tool restrictions depend on the host and active integration.'}</p>
        </div>
        <div className="grid items-center gap-8 lg:grid-cols-2">
          <div className="space-y-5">
            {checks.map(([title, body]) => <div key={title}><h3 className="font-semibold">{title}</h3><p className="mt-1 leading-7 text-text-secondary">{body}</p></div>)}
          </div>
          <figure>
            <Image src={assetPath('/dsh-write-gate.png')} width={718} height={335} alt={zh ? 'DSH 拒绝未绑定工作项的写入请求' : 'DSH refusing a write in an unbound session'} className="h-auto w-full rounded-xl" />
            <figcaption className="mt-3 text-sm leading-6 text-text-secondary">{zh ? 'Windows 实机 · Fundev 4.0.0 与 DSH 0.3.0-rc.1。已接入项目，当前会话未绑定工作项，写入被拒绝。' : 'Windows · Fundev 4.0.0 and DSH 0.3.0-rc.1. The plugin denied a write in an enrolled project because the session had no bound work item.'}</figcaption>
          </figure>
        </div>
      </div>
    </section>
  );
}
