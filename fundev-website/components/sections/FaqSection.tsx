'use client';
import { useState } from 'react';
import { ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const FAQ_ITEMS = {
  "zh": [
    {
      "question": "需要换模型或编辑器吗？",
      "answer": "可以继续使用原有工具和模型。项目会增加相应的规则、技能和工作记录。"
    },
    {
      "question": "已有项目和修复任务怎样开始？",
      "answer": "先确认现有工程、复用范围和风险。派生产品明确继承边界，修复缺陷则聚焦复现和回归。"
    },
    {
      "question": "所有项目都要走九个阶段吗？",
      "answer": "标准流程按范围判断适用阶段。无界面项目可不适用前端与预览。JAM 保留文档确认，合并前后端冲刺，不单独等待预览确认。"
    },
    {
      "question": "需要修改方案或恢复工作怎么办？",
      "answer": "提出修改意见，更新相关设计，重新核对确认和验证。中断后先查看当前工作项与会话简报，从有效记录继续。"
    },
    {
      "question": "Fundev 会限制所有写入吗？",
      "answer": "工具级约束取决于接入方式。DSH 插件需匹配版本的 Python 核心。在已接入项目中，命令文字不能代替正式确认。"
    }
  ],
  "en": [
    {
      "question": "Do I need a new model or editor?",
      "answer": "Keep your current tools and models. Fundev adds project instructions, skills and workflow records."
    },
    {
      "question": "How do I extend or fix existing software?",
      "answer": "Review the baseline and scope first. Define inherited behavior for variants, or reproduce a bug and check for regressions."
    },
    {
      "question": "Are all nine stages required?",
      "answer": "Applicability depends on scope. UI-free projects may omit frontend and preview. JAM keeps document approval and combines implementation without a separate preview gate."
    },
    {
      "question": "Can I revise or resume work?",
      "answer": "Request changes, revisit the affected design and recheck approval. Resume from the active item and recorded state."
    },
    {
      "question": "Are writes always restricted?",
      "answer": "Controls depend on the integration. The DSH plugin requires matching Python Core. Command text cannot grant formal approval."
    }
  ]
} as const;

function FaqItem({ question, answer, isOpen, onToggle, id }: { question: string; answer: string; isOpen: boolean; onToggle: () => void; id: string; }) {
  return (
    <div className="border-b border-border-muted last:border-0">
      <h3>
        <button
          id={`faq-btn-${id}`}
          aria-expanded={isOpen}
          aria-controls={`faq-content-${id}`}
          onClick={onToggle}
          className={cn('flex w-full items-center justify-between py-5 text-left', 'text-base font-medium transition-colors duration-150', isOpen ? 'text-text-primary' : 'text-text-secondary hover:text-text-primary')}
        >
          {question}
          <ChevronDown size={18} aria-hidden="true" className={cn('ml-4 shrink-0 text-text-muted transition-transform duration-200', isOpen && 'rotate-180')} />
        </button>
      </h3>
      <div id={`faq-content-${id}`} role="region" aria-labelledby={`faq-btn-${id}`} hidden={!isOpen}>
        <p className="pb-5 text-sm leading-7 text-text-secondary">{answer}</p>
      </div>
    </div>
  );
}

export function FaqSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const [openIndex, setOpenIndex] = useState<number | null>(0);
  function handleToggle(index: number) {
    setOpenIndex((prev) => (prev === index ? null : index));
  }

  return (
    <section id="faq" className={`${styles.section} ${styles.soft}`} aria-labelledby="faq-title">
      <div className="mx-auto max-w-3xl px-4 sm:px-6">
        <div className={styles.sectionHeader}>
          <h2 id="faq-title" className="text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">{locale === 'en' ? 'Frequently asked questions' : '常见问题'}</h2>
        </div>
        <div role="list" className={`${styles.surface} px-4 sm:px-6`}>
          {FAQ_ITEMS[locale].map((item, index) => (
            <div key={item.question} role="listitem">
              <FaqItem id={String(index)} question={item.question} answer={item.answer} isOpen={openIndex === index} onToggle={() => handleToggle(index)} />
            </div>
          ))}
        </div>
        <div className="mt-14 text-center" id="delivery">
          <h2 className="text-3xl font-semibold">{locale === 'zh' ? '从完成开发，到交付与发布' : 'From implementation to delivery and release'}</h2>
          <p className="mt-4 leading-7 text-text-secondary">{locale === 'zh' ? '用 fundev web 查看确认、质量报告和交付证据。测试通过后还要核对需求、运行说明与演练结果。交付就绪、正式发布和生产部署分别验证。下一次改动从已确认的基线继续。' : 'Use fundev web to check decisions and evidence. Review requirements, setup instructions and applicable rehearsals. Verify delivery readiness, publication and deployment separately. Continue from the confirmed baseline.'}</p>
          <a className="liquid-action-primary mt-6 inline-flex rounded-xl px-5 py-3" href="#get-started">{locale === 'zh' ? '开始使用 Fundev' : 'Get started with Fundev'}</a>
        </div>
      </div>
    </section>
  );
}
