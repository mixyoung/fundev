import { Selector } from '@astryxdesign/core/Selector';
import { TextInput } from '@astryxdesign/core/TextInput';
import type { Choice } from '../pages/Settings';

const domainTips: Record<string, string> = {
  '': '适合跨行业软件和开发工具。没有明确行业时保留通用，在项目描述里说明具体场景。',
  fintech: '适合支付、交易、对账等金融业务。',
  ecommerce: '适合商品、购物车、订单和履约场景。',
  medical: '适合诊疗、健康档案和医疗服务。',
  social: '适合社交关系、社区互动和消息场景。',
  iot: '适合设备接入、遥测和设备控制。',
  education: '适合课程、教学和学习评估。',
  auth: '适合以登录、身份认证和访问控制为核心的产品。',
  content: '适合内容创作、编辑和分发平台。',
  saas: '适合多租户、订阅和团队协作软件。',
};

type ContextValue = { industry?: string; domain: string };
export function ProjectContext({
  value,
  domains,
  industries,
  disabled,
  customDomain,
  setCustomDomain,
  edit,
}: {
  value: ContextValue;
  domains: Choice[];
  industries: Choice[];
  disabled: boolean;
  customDomain: boolean;
  setCustomDomain: (value: boolean) => void;
  edit: (change: Partial<ContextValue>) => void;
}) {
  const supportsIndustry = industries.length > 0;
  return (
    <div className="project-context">
      <h3>行业与应用场景</h3>
      <div className="fields catalog-fields">
        {supportsIndustry && (
          <div className="catalog-choice">
            <Selector
              label="所属行业（可选）"
              hasSearch
              options={[
                { value: 'industry:', label: '不限行业' },
                ...industries.filter((i) => i.id).map((i) => ({ value: 'industry:' + i.id, label: i.name })),
              ]}
              value={'industry:' + (value.industry || '')}
              onChange={(id) => edit({ industry: id.slice('industry:'.length) })}
              isDisabled={disabled}
            />
            <p className="muted">按国民经济行业分类的门类选择。跨行业工具可保留“不限行业”。</p>
          </div>
        )}
        <div className="catalog-choice">
          <Selector
            label="应用场景"
            hasSearch
            options={[
              ...domains.map((item) => ({ value: 'domain:' + item.id, label: item.name })),
              ...(supportsIndustry ? [{ value: 'custom', label: '自定义场景' }] : []),
            ]}
            value={customDomain ? 'custom' : 'domain:' + value.domain}
            onChange={(id) => {
              setCustomDomain(id === 'custom');
              edit({ domain: id === 'custom' ? '' : id.slice('domain:'.length) });
            }}
            isDisabled={disabled}
          />
          {customDomain && (
            <TextInput
              isRequired
              label="自定义场景名称"
              value={value.domain}
              isDisabled={disabled}
              onChange={(domain) => edit({ domain })}
            />
          )}
          <p className="muted">
            影响调研检索和文档建议。
            {customDomain
              ? '请描述项目的主要用途。'
              : domains.find((d) => d.id === value.domain)?.description ||
                domainTips[value.domain] ||
                '已保留项目中的自定义场景。'}
          </p>
        </div>
      </div>
      {!supportsIndustry && <p className="muted">当前服务提供原有的业务领域选项，暂不支持单独选择行业。</p>}
    </div>
  );
}
