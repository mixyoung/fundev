import Image from 'next/image';
import { FileText, Folder, History, LayoutDashboard, Settings, Terminal } from 'lucide-react';
import { assetPath, type SiteLocale } from '@/lib/site-locale';
import styles from './HeroSection.module.css';

const ICONS = [LayoutDashboard, History, FileText, Settings, Terminal];
const DOCUMENTS = ['PRD.md', 'Architecture.md', 'UIUX.md'];
const COMPLETED_STAGES = 2;

const COPY = {
  zh: {
    overview: '工作流概览',
    label: '界面示意',
    project: '示例项目',
    navigation: ['工作流概览', '运行历史', '待审文档', '项目配置', '宿主生态'],
    pending: '当前待办',
    review: '三份文档已生成，等待确认',
    reviewNote: '人工确认通过后进入实施方案。',
    progress: '流水线进度',
    pipeline: '流水线',
    stages: ['需求研究', '文档生成', '三文档确认', '实施方案', '前端实现', '预览确认', '后端实现', '质量门禁', '交付'],
    statuses: ['已完成', '待确认', '未开始'],
    docs: '待审文档',
    documents: ['产品需求', '技术架构', '界面设计'],
    activity: '最近活动',
    events: ['三份核心文档已生成', '需求研究完成', '工作流开始'],
    caption: 'Fundev 控制台界面示意',
    link: '查看九阶段流程',
  },
  en: {
    overview: 'Workflow overview',
    label: 'Example interface',
    project: 'Example project',
    navigation: ['Workflow overview', 'Run history', 'Documents', 'Project settings', 'Hosts'],
    pending: 'Next step',
    review: 'Three documents ready for approval',
    reviewNote: 'Approve the documents to move on to the implementation plan.',
    progress: 'Pipeline progress',
    pipeline: 'Pipeline',
    stages: ['Research', 'Draft documents', 'Document approval', 'Implementation plan', 'Frontend', 'Preview approval', 'Backend', 'Quality gate', 'Delivery'],
    statuses: ['Complete', 'Awaiting approval', 'Not started'],
    docs: 'Documents to review',
    documents: ['Product requirements', 'Architecture', 'UI design'],
    activity: 'Recent activity',
    events: ['Core documents drafted', 'Research completed', 'Workflow started'],
    caption: 'Fundev console example',
    link: 'Explore the nine stages',
  },
} as const;

export function WorkflowPreview({ locale }: { locale: SiteLocale }) {
  const copy = COPY[locale];
  const stageTotal = String(copy.stages.length).padStart(2, '0');
  const progress = `${String(COMPLETED_STAGES).padStart(2, '0')} / ${stageTotal}`;
  const mark = assetPath('/fundev-icon.svg');

  return (
    <figure className={styles.preview}>
      <div className={styles.window} role="img" aria-label={`${copy.caption}. ${copy.review}. ${copy.progress} ${progress}.`}>
        <div aria-hidden="true">
          <div className={styles.windowBar}>
            <span>Fundev / {copy.overview}</span>
            <span className={styles.windowNote}>{copy.label}</span>
          </div>

          <div className={styles.console}>
            <div className={styles.rail}>
              <div className={styles.railBrand}>
                <Image src={mark} alt="" width={18} height={18} />
                <strong>Fundev</strong>
              </div>
              <div className={styles.project}><Folder size={13} />{copy.project}</div>
              <ul className={styles.railItems}>
                {copy.navigation.map((item, index) => {
                  const Icon = ICONS[index];
                  return <li key={item}><Icon size={13} />{item}</li>;
                })}
              </ul>
            </div>

            <div className={styles.workspace}>
              <div className={styles.workspaceTitle}>{copy.overview}</div>
              <div className={styles.next}>
                <div>
                  <div className={styles.nextLabel}><span />{copy.pending}</div>
                  <strong className={styles.nextTitle}>{copy.review}</strong>
                  <p>{copy.reviewNote}</p>
                </div>
                <div className={styles.progress}>
                  <div className={styles.progressLabel}><span>{copy.progress}</span><code>{progress}</code></div>
                  <div className={styles.progressBars} style={{ gridTemplateColumns: `repeat(${copy.stages.length}, 1fr)` }}>
                    {copy.stages.map((stage, index) => (
                      <span key={stage} data-status={index < COMPLETED_STAGES ? 'done' : index === COMPLETED_STAGES ? 'waiting' : 'pending'} />
                    ))}
                  </div>
                </div>
              </div>

              <div className={styles.panels}>
                <div className={styles.panel}>
                  <div className={styles.panelTitle}><strong>{copy.pipeline}</strong><code>{stageTotal}</code></div>
                  <ol className={styles.stages}>
                    {copy.stages.map((stage, index) => {
                      const status = index < COMPLETED_STAGES ? 0 : index === COMPLETED_STAGES ? 1 : 2;
                      return (
                        <li key={stage} data-current={status === 1}>
                          <code>{String(index + 1).padStart(2, '0')}</code>
                          <span>{stage}</span>
                          <span className={styles.statusPill} data-status={status}>{copy.statuses[status]}</span>
                        </li>
                      );
                    })}
                  </ol>
                </div>

                <div className={styles.details}>
                  <div className={styles.panel}>
                    <div className={styles.panelTitle}><strong>{copy.docs}</strong><code>{DOCUMENTS.length}</code></div>
                    <ul className={styles.documents}>
                      {copy.documents.map((document, index) => (
                        <li key={document}>
                          <span className={styles.fileIcon}><FileText size={11} /></span>
                          <span><strong>{document}</strong><code>{DOCUMENTS[index]}</code></span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className={styles.panel}>
                    <div className={styles.panelTitle}><strong>{copy.activity}</strong></div>
                    <ul className={styles.activity}>
                      {copy.events.map((event) => <li key={event}><span />{event}</li>)}
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div
        className={styles.dock}
        style={{ backgroundImage: `url("${assetPath('/liquid-dock.webp')}")` }}
        aria-hidden="true"
      />

      <figcaption className={styles.caption}>
        <span>{copy.caption}</span>
        <a href="#pipeline">{copy.link}</a>
      </figcaption>
    </figure>
  );
}
