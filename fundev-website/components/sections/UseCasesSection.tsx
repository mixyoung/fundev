import { getWorkflowStages } from '@/lib/workflow-copy';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const example = {
  zh: [
    '每节陶艺课限 12 人。先查明重复报名、候补顺序和取消时间的规则。',
    '把课程容量写进需求，设计并发处理方式，画出预约、候补和取消状态。',
    '你选择按登记顺序自动递补。首版不收款，学员在预约记录中查看结果。',
    '把容量、重复报名和候补顺序分别写成任务，约定每项验收结果。',
    '在手机上运行预约页，分别查看有余位和已满员的课程。',
    '你发现候补看起来像报名成功。调整状态文案，重新运行，再请你确认。',
    '接入真实数据，处理并发预约、取消和递补，让学员与管理员看到一致的结果。',
    '模拟两人争抢最后一个名额。若两人都成功，修正并发处理，再测重复取消和递补。',
    '你核对正式名单最多 12 人，取消仅递补一次。查看测试记录和运行说明，再决定是否发布。',
  ],
  en: [
    'A pottery class has 12 seats. Clarify duplicate bookings, queue order and cancellation deadlines.',
    'Document capacity, design concurrency handling and sketch the three booking states.',
    'You choose automatic promotion in queue order. Leave payments out and show updates in booking history.',
    'Turn capacity, duplicate handling and queue order into tasks with separate acceptance checks.',
    'Try booking on a phone with both available and full classes.',
    'A waiting-list entry looks confirmed. Revise the wording, rerun the preview and request approval again.',
    'Connect the database and keep student and staff views consistent across bookings and cancellations.',
    'Send two requests for the last seat. If both succeed, fix concurrency and repeat the tests, including duplicate cancellations.',
    'Check for at most 12 confirmed students and one promotion per cancellation. Review evidence and decide whether to release.',
  ],
};

export function UseCasesSection({ locale }: { locale: SiteLocale }) {
  const zh = locale === 'zh';
  return (
    <section id="example" className={styles.section} aria-labelledby="example-title">
      <div className={styles.shell}>
        <div className={styles.sectionHeader}>
          <h2 id="example-title" className="text-3xl font-semibold sm:text-4xl">{zh ? '最后一个名额，两个人同时预约怎么办？' : 'One seat left. Two people try to book it.'}</h2>
          <p className="text-text-secondary">{zh ? '陶艺工作室预约系统 · 流程示例' : 'Pottery studio bookings · Illustrative workflow'}</p>
        </div>
        <ol className="mx-auto max-w-4xl divide-y divide-border-muted">
          {getWorkflowStages(locale).map((stage, i) => (
            <li key={stage.id} className="grid items-baseline gap-2 py-4 sm:grid-cols-[3rem_12rem_1fr]">
              <span className="font-mono text-accent-blue">{String(i + 1).padStart(2, '0')}</span>
              <strong>{stage.label}</strong><p className="leading-7 text-text-secondary">{example[locale][i]}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
