'use client';

import { useState, type ReactNode } from 'react';
import { ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';

type Entry = { question: string; answer: ReactNode };

export function FaqList({ items }: { items: readonly Entry[] }) {
  const [openIndex, setOpenIndex] = useState<number | null>(0);
  function handleToggle(index: number) {
    setOpenIndex((prev) => (prev === index ? null : index));
  }

  return (
    <div className="divide-y divide-border-muted">
      {items.map(({ question, answer }, index) => {
        const isOpen = openIndex === index;
        return (
          <div key={question}>
            <h3>
              <button
                type="button"
                id={`faq-btn-${index}`}
                aria-expanded={isOpen}
                aria-controls={`faq-content-${index}`}
                onClick={() => handleToggle(index)}
                className={cn(
                  'flex w-full items-center justify-between py-5 text-left text-base font-medium transition-colors',
                  isOpen ? 'text-text-primary' : 'text-text-secondary hover:text-text-primary'
                )}
              >
                {question}
                <ChevronDown
                  size={18}
                  aria-hidden="true"
                  className={cn('ml-4 shrink-0 text-text-muted transition-transform', isOpen && 'rotate-180')}
                />
              </button>
            </h3>
            <div id={`faq-content-${index}`} role="region" aria-labelledby={`faq-btn-${index}`} hidden={!isOpen}>
              <p className="pb-5 text-sm leading-7 text-text-secondary">{answer}</p>
            </div>
          </div>
        );
      })}
    </div>
  );
}
