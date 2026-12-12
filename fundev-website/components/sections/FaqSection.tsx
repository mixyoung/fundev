'use client';
import { useState } from 'react';
import { ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const FAQ_ITEMS = {
  zh: [
    {
      question: '宿主和 Fundev 的关系到底是什么？',
      answer: '宿主负责模型、联网、调用工具、改代码和运行项目。Fundev 管理需求研究、三份核心文档、两道人工确认、前端运行验证、质量门禁和交付标准。',
    },
    {
      question: '和提示词模板有什么区别？',
      answer: '提示词模板只作用于当前对话。Fundev 接入宿主后，会持续记录人工确认、运行验证、质量门禁、交付状态和发布就绪检查。',
    },
    {
      question: '和项目规范工具有什么区别？',
      answer: '项目规范工具着重说明要实现什么。Fundev 管理宿主里的整个 AI 开发过程，将需求研究、三份核心文档、规范、前后端实现、测试和交付放在同一条流水线上。',
    },
    {
      question: '宿主不支持斜杠命令时怎么启动？',
      answer: '按宿主矩阵给出的首句提示启动。支持文本触发的宿主可以使用 fundev:，其他入口以对应宿主的接入方式为准。',
    },
  ],
  en: [
    {
      question: 'Host and Fundev',
      answer: 'The host handles the model, browsing, tool calls, file edits, and execution. Fundev governs research, the three core documents, two human approvals, frontend runtime verification, quality gates, and delivery standards.',
    },
    {
      question: 'Prompt template vs Fundev',
      answer: 'A prompt template only affects one conversation. Fundev installs into host protocol surfaces and persists approval gates, runtime validation, quality gates, delivery state, and release readiness.',
    },
    {
      question: 'How does Fundev differ from specification tools?',
      answer: 'Specification tools focus on what to implement. Fundev governs the AI development process inside the host, covering research, the three core documents, the specification, frontend and backend implementation, testing, and delivery.',
    },
    {
      question: 'How do I start in a host without slash commands?',
      answer: 'Use the first prompt shown in the host matrix. Hosts that support a text trigger can use fundev:. Other entry points depend on the host integration.',
    },
  ],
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
      </div>
    </section>
  );
}
