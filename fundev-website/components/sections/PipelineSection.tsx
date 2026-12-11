'use client';

import { useRef, useState, type KeyboardEvent } from 'react';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const PHASES = [
  'research', 'docs', 'docs_confirm', 'spec', 'frontend', 'preview_confirm', 'backend', 'quality', 'delivery',
] as const;

type Phase = (typeof PHASES)[number];

const COPY = {
  zh: {
    title: '九个阶段，两道人工确认',
    body: '从需求研究到交付，每一步都有可核对的产物。标准流程会在三文档和前端预览处等你确认。',
    gate: '人工确认',
    artifacts: '产物',
    condition: '继续条件',
    next: '下一阶段',
    done: '交付完成',
    stages: {
      research: { label: '研究', description: '先读取本地知识，再研究同类产品，明确边界条件、异常路径和验收口径。', output: '研究记录', rule: '研究结论已记录' },
      docs: { label: '三文档', description: '撰写需求、架构和界面设计三份核心文档，供后续审查和确认。', output: 'PRD、架构、UI/UX', rule: '三份文档齐全' },
      docs_confirm: { label: '文档确认', description: '审阅需求、架构和界面设计。文档确认后，宿主可以创建 Spec 和任务清单。', output: '三文档确认记录', rule: '用户确认三份文档' },
      spec: { label: '规格', description: '把已确认的文档整理成实施方案、任务清单与逐项验收标准。', output: 'proposal.md、tasks.md', rule: '实施任务与验收标准可核对' },
      frontend: { label: '前端', description: '先交付能运行的页面，记录运行验证结果，并准备供用户检查的前端预览。', output: '前端预览、运行验证记录', rule: '前端运行验证通过' },
      preview_confirm: { label: '预览确认', description: '查看实际运行的前端页面，确认交互与界面符合预期，再进入后端和联调。', output: '前端预览确认记录', rule: '用户确认前端预览' },
      backend: { label: '后端', description: '实现 API 和数据层，完成前后端联调，并用测试核对 Spec 中的关键行为。', output: '后端代码、联调测试', rule: '联调测试通过' },
      quality: { label: '质量', description: '通过界面审查、红队检查与回归验证核对项目标准，记录需要修正的地方。', output: '质量报告、回归结果', rule: '项目质量门禁通过' },
      delivery: { label: '交付', description: '准备交付包，完成发布演练，并整理 Proof Pack 及交付归档。', output: '交付清单、Proof Pack', rule: '交付包就绪，发布演练通过' },
    },
  },
  en: {
    title: 'Nine stages, two approval gates',
    body: 'Each stage leaves evidence you can review. The standard workflow waits for approval of the core docs and the frontend preview.',
    gate: 'User approval',
    artifacts: 'Output',
    condition: 'Before proceeding',
    next: 'Next stage',
    done: 'Delivery complete',
    stages: {
      research: { label: 'Research', description: 'Read local knowledge, research comparable products, and record scope, edge cases, and acceptance criteria.', output: 'Research notes', rule: 'Record the research findings' },
      docs: { label: 'Core docs', description: 'Write the requirements, architecture, and interface design documents for review.', output: 'PRD, architecture, UI/UX', rule: 'Complete all three documents' },
      docs_confirm: { label: 'Doc approval', description: 'Review the requirements, architecture, and interface design. Once approved, the host can create the spec and task list.', output: 'Document approval record', rule: 'User approves all three documents' },
      spec: { label: 'Spec', description: 'Turn the approved documents into a proposal, task list, and acceptance criteria that can be checked during implementation.', output: 'proposal.md, tasks.md', rule: 'Tasks and criteria are ready to check' },
      frontend: { label: 'Frontend', description: 'Build runnable pages, record the runtime verification, and prepare the frontend preview for review.', output: 'Working preview, runtime record', rule: 'Frontend runtime verification passes' },
      preview_confirm: { label: 'Preview approval', description: 'Review the running frontend and confirm the interface and interactions before backend integration begins.', output: 'Frontend preview approval record', rule: 'User approves the preview' },
      backend: { label: 'Backend', description: 'Implement the API and data layer, wire the frontend to the backend, and test the key behaviors against the spec.', output: 'Backend code, integration tests', rule: 'Integration tests pass' },
      quality: { label: 'Quality', description: 'Run UI review, red-team checks, and regressions against the project criteria. Record and resolve findings.', output: 'Quality and regression reports', rule: 'Project quality gates pass' },
      delivery: { label: 'Delivery', description: 'Prepare the delivery package, rehearse the release, and assemble the Proof Pack and archive.', output: 'Delivery manifest, Proof Pack', rule: 'Package is ready and rehearsal passes' },
    },
  },
} as const;

function isApproval(phase: Phase) {
  return phase === 'docs_confirm' || phase === 'preview_confirm';
}

export function PipelineSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const [active, setActive] = useState<Phase>('docs_confirm');
  const tabs = useRef<HTMLDivElement>(null);
  const copy = COPY[locale];

  function moveTab(event: KeyboardEvent<HTMLButtonElement>, index: number) {
    const last = PHASES.length - 1;
    const targets: Record<string, number | undefined> = {
      ArrowRight: index === last ? 0 : index + 1,
      ArrowLeft: index === 0 ? last : index - 1,
      Home: 0,
      End: last,
    };
    const next = targets[event.key];
    if (next === undefined) return;
    event.preventDefault();
    setActive(PHASES[next]);
    tabs.current?.querySelectorAll('button')[next]?.focus();
  }

  return (
    <section id="pipeline" className={`${styles.section} ${styles.soft}`} aria-labelledby="pipeline-title">
      <div className={styles.shell}>
        <div className={`${styles.sectionHeader} ${styles.splitHeader}`}>
          <h2 id="pipeline-title" className="text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">{copy.title}</h2>
          <p className="text-base leading-relaxed text-text-secondary">{copy.body}</p>
        </div>

        <div ref={tabs} className={styles.track} role="tablist" aria-labelledby="pipeline-title">
          {PHASES.map((phase, index) => (
            <button
              key={phase}
              id={`pipeline-tab-${phase}`}
              type="button"
              role="tab"
              aria-controls={`pipeline-panel-${phase}`}
              aria-selected={active === phase}
              tabIndex={active === phase ? 0 : -1}
              data-gate={isApproval(phase)}
              onClick={() => setActive(phase)}
              onKeyDown={(event) => moveTab(event, index)}
              className={`${styles.stageTab} text-text-primary`}
            >
              <span className={`${styles.stageDot} font-mono text-xs font-semibold`} aria-hidden="true">{String(index + 1).padStart(2, '0')}</span>
              <span className="text-sm font-medium">{copy.stages[phase].label}</span>
              {isApproval(phase) && <span className="text-[11px] text-status-yellow">{copy.gate}</span>}
            </button>
          ))}
        </div>

        {PHASES.map((phase, index) => {
          const stage = copy.stages[phase];
          const next = PHASES[index + 1];
          return (
            <div key={phase} id={`pipeline-panel-${phase}`} role="tabpanel" aria-labelledby={`pipeline-tab-${phase}`} hidden={active !== phase} tabIndex={0} className={`${styles.surface} ${styles.stagePanel}`}>
              <div>
                <p className="mb-2 font-mono text-xs text-accent-blue">{phase}</p>
                <h3 className="mb-2 text-xl font-semibold text-text-primary">{stage.label}</h3>
                <p className="max-w-xl text-sm leading-7 text-text-secondary">{stage.description}</p>
              </div>
              <dl className={`${styles.stageFacts} grid gap-2 text-sm`}>
                <div className="grid grid-cols-[max-content_1fr] gap-3"><dt className="text-text-muted">{copy.artifacts}</dt><dd className="text-text-primary">{stage.output}</dd></div>
                <div className="grid grid-cols-[max-content_1fr] gap-3"><dt className="text-text-muted">{copy.condition}</dt><dd className="text-text-primary">{stage.rule}</dd></div>
                <div className="grid grid-cols-[max-content_1fr] gap-3"><dt className="text-text-muted">{copy.next}</dt><dd className="text-text-primary">{next ? copy.stages[next].label : copy.done}</dd></div>
              </dl>
            </div>
          );
        })}
      </div>
    </section>
  );
}
