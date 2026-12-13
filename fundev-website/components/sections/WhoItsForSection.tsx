import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

export function WhoItsForSection({ locale }: { locale: SiteLocale }) {
  const zh = locale === 'zh';
  const choices = zh ? [
    ['自动递补', '按登记顺序补位，减少日常操作。需要让学员看清自己何时从候补转为正式预约。'],
    ['人工确认', '工作人员能协调临时变动。学员需要等待，后台也要增加处理入口。'],
  ] : [
    ['Promote automatically', 'Fill a seat in queue order. Students need a clear way to see when their booking becomes confirmed.'],
    ['Ask staff to confirm', 'Staff can handle exceptions. Students must wait, and the staff dashboard needs a review action.'],
  ];
  return (
    <section className={styles.section} aria-labelledby="guidance">
      <div className={styles.shell}>
        <div className={styles.sectionHeader}>
          <h2 id="guidance" className="text-3xl font-semibold sm:text-4xl">{zh ? '每个阶段，你都知道下一步该做什么' : 'Know what comes next'}</h2>
          <p className="leading-7 text-text-secondary">{zh ? '示例 · 研究和方案已完成。现在需要确认，有人取消时谁来决定递补？' : 'Example · Research and design are ready. Who decides how to fill a cancelled seat?'}</p>
        </div>
        <div className="grid gap-5 md:grid-cols-2">
          {choices.map(([title, body]) => (
            <article key={title} className={`${styles.surface} p-6`}>
              <h3 className="text-xl font-semibold">{title}</h3>
              <p className="mt-3 leading-7 text-text-secondary">{body}</p>
            </article>
          ))}
        </div>
        <p className="mx-auto mt-6 max-w-3xl text-center leading-7">{zh ? '工作室人手有限，建议自动递补。你确认后，AI 会把这条规则拆成实现任务和验收用例。' : 'For a small studio, automatic promotion saves staff time. Once you approve it, the rule becomes an implementation task and an acceptance test.'}</p>
      </div>
    </section>
  );
}
