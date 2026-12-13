'use client';

import { useRef, useState, type KeyboardEvent } from 'react';
import type { SiteLocale } from '@/lib/site-locale';
import { getWorkflowStages, type WorkflowStageId } from '@/lib/workflow-copy';
import styles from './HomepageSections.module.css';

const COPY = {
  zh: {
    title: '九个阶段，两次拍板，逐项验收',
    body: '标准 UI 流程在核心文档和前端预览处等你确认。点击阶段查看成果和继续条件。无界面项目与 JAM 冲刺按各自的规则执行。',
    gate: '人工确认',
    artifacts: '产物',
    condition: '继续条件',
    next: '下一阶段',
    done: '按约定验收，发布另行授权',
    stages: {
      research: { description: '先读取本地知识，再研究同类产品，明确边界条件、异常路径和验收口径。', output: '研究记录', rule: '研究结论已记录' },
      docs: { description: '撰写产品需求、技术架构和界面设计三份核心文档，供后续审阅和确认。', output: '产品需求文档、技术架构文档、界面设计文档', rule: '三份文档齐全' },
      docs_confirm: { description: '审阅并确认产品需求、技术架构和界面设计三份核心文档。确认后拆解任务。', output: '核心文档确认记录', rule: '用户确认三份核心文档' },
      spec: { description: '把已确认的文档整理成规范、任务清单与逐项验收标准。', output: 'proposal.md、tasks.md', rule: '实施任务与验收标准可核对' },
      frontend: { description: '先交付能运行的页面，记录运行验证结果，并准备供用户检查的前端预览。', output: '前端预览、运行验证记录', rule: '前端运行验证通过' },
      preview_confirm: { description: '查看实际运行的前端页面，确认交互与界面符合预期，再进入后端和联调。', output: '前端预览确认记录', rule: '用户确认前端预览' },
      backend: { description: '实现 API 和数据层，完成前后端联调，并用测试核对规范中的关键行为。', output: '后端代码、联调测试', rule: '联调测试通过' },
      quality: { description: '通过界面审查、红队检查与回归验证核对项目标准，记录需要修正的地方。', output: '质量报告、回归结果', rule: '项目质量门禁通过' },
      delivery: { description: '核对产品版本、交付清单和验收证据，完成适用的发布演练。', output: '交付清单、交付证据包', rule: '交付包就绪，适用的演练通过' },
    },
  },
  en: {
    title: 'Nine stages, two approval gates',
    body: 'Each stage leaves evidence you can review. Standard UI projects require document and preview approval. UI-free projects and JAM sprints follow different rules.',
    gate: 'User approval',
    artifacts: 'Output',
    condition: 'Before proceeding',
    next: 'Next stage',
    done: 'Review the result. Authorize publication separately.',
    stages: {
      research: { description: 'Read local knowledge, research comparable products, and record scope, edge cases, and acceptance criteria.', output: 'Research notes', rule: 'Record the research findings' },
      docs: { description: 'Write the product requirements, technical architecture, and interface design documents for review.', output: 'Product requirements, technical architecture, interface design', rule: 'Complete all three documents' },
      docs_confirm: { description: 'Review and approve the product requirements, technical architecture, and interface design documents before specification creation.', output: 'Core document approval record', rule: 'User approves all three core documents' },
      spec: { description: 'Turn the approved documents into a proposal, task list, and acceptance criteria that can be checked during implementation.', output: 'proposal.md, tasks.md', rule: 'Tasks and criteria are ready to check' },
      frontend: { description: 'Build runnable pages, record the runtime verification, and prepare the frontend preview for review.', output: 'Working preview, runtime record', rule: 'Frontend runtime verification passes' },
      preview_confirm: { description: 'Review the running frontend and confirm the interface and interactions before backend integration begins.', output: 'Frontend preview approval record', rule: 'User approves the preview' },
      backend: { description: 'Implement the API and data layer, wire the frontend to the backend, and test the key behaviors against the specification.', output: 'Backend code, integration tests', rule: 'Integration tests pass' },
      quality: { description: 'Run UI review, red-team checks, and regressions against the project criteria. Record and resolve findings.', output: 'Quality and regression reports', rule: 'Project quality gates pass' },
      delivery: { description: 'Prepare the delivery package, rehearse the release, and assemble the delivery evidence and archive.', output: 'Delivery manifest, Proof Pack', rule: 'Package ready and applicable rehearsals passed' },
    },
  },
} as const;

export function PipelineSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const [active, setActive] = useState<WorkflowStageId>('docs_confirm');
  const tabs = useRef<HTMLDivElement>(null);
  const copy = COPY[locale];
  const stages = getWorkflowStages(locale);

  function moveTab(event: KeyboardEvent<HTMLButtonElement>, index: number) {
    const last = stages.length - 1;
    const targets: Record<string, number | undefined> = {
      ArrowRight: index === last ? 0 : index + 1,
      ArrowLeft: index === 0 ? last : index - 1,
      Home: 0,
      End: last,
    };
    const next = targets[event.key];
    if (next === undefined) return;
    event.preventDefault();
    setActive(stages[next].id);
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
          {stages.map(({ id: phase, label, requiresApproval }, index) => (
            <button
              key={phase}
              id={`pipeline-tab-${phase}`}
              type="button"
              role="tab"
              aria-controls={`pipeline-panel-${phase}`}
              aria-selected={active === phase}
              tabIndex={active === phase ? 0 : -1}
              data-gate={requiresApproval}
              onClick={() => setActive(phase)}
              onKeyDown={(event) => moveTab(event, index)}
              className={`${styles.stageTab} text-text-primary`}
            >
              <span className={`${styles.stageDot} font-mono text-xs font-semibold`} aria-hidden="true">{String(index + 1).padStart(2, '0')}</span>
              <span className="text-sm font-medium">{label}</span>
              {requiresApproval && <span className="text-[11px] text-status-yellow">{copy.gate}</span>}
            </button>
          ))}
        </div>

        {stages.map(({ id: phase, label }, index) => {
          const stage = copy.stages[phase];
          const next = stages[index + 1];
          return (
            <div key={phase} id={`pipeline-panel-${phase}`} role="tabpanel" aria-labelledby={`pipeline-tab-${phase}`} hidden={active !== phase} tabIndex={0} className={`${styles.surface} ${styles.stagePanel}`}>
              <div>
                <h3 className="mb-2 text-xl font-semibold text-text-primary">{label}</h3>
                <p className="max-w-xl text-sm leading-7 text-text-secondary">{stage.description}</p>
              </div>
              <dl className={`${styles.stageFacts} grid gap-2 text-sm`}>
                <div className="grid grid-cols-[max-content_1fr] gap-3"><dt className="text-text-muted">{copy.artifacts}</dt><dd className="text-text-primary">{stage.output}</dd></div>
                <div className="grid grid-cols-[max-content_1fr] gap-3"><dt className="text-text-muted">{copy.condition}</dt><dd className="text-text-primary">{stage.rule}</dd></div>
                <div className="grid grid-cols-[max-content_1fr] gap-3"><dt className="text-text-muted">{copy.next}</dt><dd className="text-text-primary">{next?.label ?? copy.done}</dd></div>
              </dl>
            </div>
          );
        })}
      </div>
    </section>
  );
}
