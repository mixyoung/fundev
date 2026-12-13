import { Sparkles } from 'lucide-react';
import { Footer } from '@/components/layout/Footer';
import { Nav } from '@/components/layout/Nav';
import { FaqList } from '@/components/ui/FaqList';
import { publishedBenefits } from '@/lib/benefits';
import { CONTACT_EMAIL } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import { BenefitTable } from './BenefitTable';

const email = (
  <a
    className="text-accent-blue underline underline-offset-4 hover:text-accent-blue-hover"
    href={`mailto:${CONTACT_EMAIL}`}
  >
    {CONTACT_EMAIL}
  </a>
);

const COPY = {
  zh: {
    title: '专属福利汇总',
    intro: '点击「前往」领取福利。如需优惠码，点一下即可复制。',
    faqTitle: '常见问题',
    questions: [
      {
        question: '如何领取专属福利？',
        answer: '选择你感兴趣的福利，点击「前往」打开合作伙伴网站。部分福利仅限新用户，注册或付款前请先核对领取条件。',
      },
      {
        question: '优惠码在哪里填写？',
        answer: '点击优惠码即可复制。在合作伙伴的注册、充值或结算页面，找到优惠码输入框并粘贴。付款前请核对实际优惠金额。',
      },
      {
        question: '可以和其他优惠一起使用吗？',
        answer: '每家合作伙伴的规则不同。请查看活动说明，或在下单前向对方客服确认。',
      },
      {
        question: '如何为 Fundev 用户提供福利？',
        answer: <>请发邮件至 {email}，附上产品网址、福利内容、适用条件和领取方式。如有截止日期，也请一并注明。</>,
      },
    ],
  },
  en: {
    title: 'Exclusive partner offers',
    intro: 'Follow the partner link to claim your offer. Click any promo code to copy it.',
    faqTitle: 'Frequently asked questions',
    questions: [
      {
        question: 'How do I claim an offer?',
        answer: 'Choose an offer and follow the link to the partner’s website. Some deals are for new customers only, so check the terms before you sign up or pay.',
      },
      {
        question: 'Where do I enter my promo code?',
        answer: 'Click the code to copy it. Depending on the offer, paste it when you sign up, add credit or check out. Make sure the discount appears before you pay.',
      },
      {
        question: 'Can I combine offers?',
        answer: 'Each partner sets its own rules. Check the terms on the partner’s site or contact their support team before you order.',
      },
      {
        question: 'How can I offer a perk to Fundev users?',
        answer: <>Email {email} with a link to your product, what you’re offering, who qualifies and how to redeem it. Include the end date if the offer expires.</>,
      },
    ],
  },
} as const;

export function BenefitsPageContent({ locale }: { locale: SiteLocale }) {
  const copy = COPY[locale];

  return (
    <>
      <Nav locale={locale} />
      <main id="main-content" className="mx-auto max-w-[1072px] px-4 pb-20 pt-28 sm:px-6 sm:pt-32">
        <header className="mb-9 text-center sm:mb-11">
          <span className="inline-flex items-center gap-2 rounded-full border border-border-default bg-bg-tertiary px-4 py-1.5 text-sm font-medium text-accent-blue">
            <Sparkles aria-hidden="true" size={15} /> Fundev Perks
          </span>
          <h1 className="mt-4 text-3xl font-bold tracking-tight text-text-primary sm:text-4xl">
            {copy.title}
          </h1>
          <p className="mx-auto mt-3 max-w-2xl text-balance leading-7 text-text-secondary">{copy.intro}</p>
        </header>
        <BenefitTable offers={publishedBenefits()} locale={locale} />
        <section className="mx-auto mt-16 max-w-3xl sm:mt-24" aria-labelledby="faq-title">
          <h2 id="faq-title" className="mb-6 text-center text-2xl font-bold tracking-tight sm:text-3xl">
            {copy.faqTitle}
          </h2>
          <FaqList items={copy.questions} />
        </section>
      </main>
      <Footer locale={locale} />
    </>
  );
}
