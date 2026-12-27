import { useState, useRef } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { TextArea } from '@astryxdesign/core/TextArea';
import { TextInput } from '@astryxdesign/core/TextInput';
import { NumberInput } from '@astryxdesign/core/NumberInput';
import { FormLayout } from '@astryxdesign/core/FormLayout';
import { Selector } from '@astryxdesign/core/Selector';
import { MultiSelector } from '@astryxdesign/core/MultiSelector';
import { api, errorText, uncertain, writeError } from '../api';
import { Fact, Feedback, type Notice, LoadState, useGuardedDraft, Modal } from '../common';
import {
  limits,
  settingKeys,
  suggestedLanguages,
  uninitialized,
  describeChanges,
  changedFields,
  validSettings,
  type Settings,
} from '../workflow';
import { useApi } from '../resources';

export type Choice = { id: string; name: string; description?: string };
type Catalog = Record<'platforms' | 'frontends' | 'backends' | 'domains' | 'languages', Choice[]>;
const choices = [
  ['platform', '目标平台', 'platforms'],
  ['frontend', '前端框架', 'frontends'],
  ['backend', '后端技术', 'backends'],
] as const;
const hints = {
  quality_gate: '质量检查的目标分数。项目有既定验收标准时请保持原值。',
  host_compatibility_min_score: '开发工具接入报告的最低综合分，衡量规则和工具是否可用。',
  host_compatibility_min_ready_hosts:
    '至少要有几个开发工具接入就绪。例如仅使用 Codex 时，1 表示至少一个可用。',
};
const defaults = {
  name: '',
  description: '',
  platform: 'web',
  frontend: 'react',
  backend: 'node',
  domain: '',
  language_preferences: [] as string[],
  quality_gate: 80,
  host_compatibility_min_score: 80,
  host_compatibility_min_ready_hosts: 1,
};
type Config = typeof defaults & { version?: string; database?: string };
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
const keys = [...settingKeys, 'description', 'domain'] as const;
export function options(items: Choice[] = []) {
  return items.map((c) => ({ value: c.id, label: c.name }));
}

export function Parameters({
  value,
  onChange,
  languages,
  busy,
  onInvalid,
  suggestions = [],
}: {
  value: Settings;
  onChange: (s: Settings) => void;
  languages: Choice[];
  suggestions?: string[];
  busy: boolean;
  onInvalid: (invalid: boolean) => void;
}) {
  const invalid = useRef(new Set<string>());
  const languageOptions = options(languages);
  for (const id of value.language_preferences) {
    if (!languageOptions.some((option) => option.value === id))
      languageOptions.push({ value: id, label: id });
  }
  const recommended = suggestions.filter((id) => languages.some((language) => language.id === id));
  const extra = recommended.filter((id) => !value.language_preferences.includes(id));
  return (
    <FormLayout>
      <MultiSelector
        label="编程语言偏好"
        triggerDisplay="labels"
        placeholder="搜索并选择编程语言，可多选"
        hasSearch
        options={languageOptions}
        value={value.language_preferences}
        isDisabled={busy}
        onChange={(list) => onChange({ ...value, language_preferences: list })}
      />
      <p className="muted">用于生成文档和实现建议。留空表示不指定偏好，不改变界面语言或项目技术栈。</p>
      {recommended.length > 0 && (
        <div className="row">
          <span>按技术栈建议</span>
          {recommended.map((id) => (
            <span key={id} className="tag">
              {languages.find((x) => x.id === id)?.name}
            </span>
          ))}
          {extra.length > 0 ? (
            <Button
              label="加入建议"
              size="sm"
              isDisabled={busy}
              onClick={() =>
                onChange({ ...value, language_preferences: [...value.language_preferences, ...extra] })
              }
            />
          ) : (
            <span className="muted">已包含</span>
          )}
        </div>
      )}
      <details className="advanced">
        <summary>高级设置 · 质量和开发工具接入要求</summary>
        <p className="muted">
          宿主指运行 Fundev 的开发工具，例如 Codex。以下数值是通过检查的要求，调整它们无法修复连接问题。
        </p>
        <div className="fields three">
          {limits.map(([key, label, max]) => (
            <NumberInput
              key={key}
              label={label}
              min={0}
              max={max}
              step={1}
              isRequired
              isIntegerOnly
              hasClear
              isDisabled={busy}
              value={Number.isFinite(value[key]) ? value[key] : null}
              description={hints[key] + '（整数 0–' + max + '）'}
              onEntryErrorChange={(e) => {
                if (e) invalid.current.add(key);
                else invalid.current.delete(key);
                onInvalid(!!invalid.current.size);
              }}
              onChange={(v) => onChange({ ...value, [key]: v ?? NaN })}
            />
          ))}
        </div>
      </details>
    </FormLayout>
  );
}

export default function Setup({
  projectDir,
  onProjectChanged,
  openDesign,
  readOnly,
}: {
  projectDir: string;
  onProjectChanged: () => void;
  openDesign: () => void;
  readOnly: boolean;
}) {
  const query = { project_dir: projectDir };
  const config = useApi<Config>('/api/config', query);
  const catalog = useApi<Catalog>('/api/catalogs');
  const init = uninitialized(config.error);
  const [draft, setDraft] = useState<Config>();
  const [origin, setOrigin] = useState<Config>();
  const [invalid, setInvalid] = useState(false);
  const [busy, setBusy] = useState(false);
  const [confirm, setConfirm] = useState(false);
  const [blocked, setBlocked] = useState(false);
  const [notice, setNotice] = useState<Notice>();
  const lock = useRef(false);
  const value = draft ?? (init ? defaults : config.data) ?? defaults;
  const base = origin ?? config.data;
  function edit(change: Partial<Config>) {
    if (!draft) setOrigin(init ? undefined : config.data);
    setDraft({ ...value, ...change });
    setNotice(undefined);
  }
  useGuardedDraft(!!draft, busy);
  const changes = base ? describeChanges(base, value, catalog.data?.domains, catalog.data?.languages) : [];
  const domains = [...(catalog.data?.domains ?? [])];
  for (const domain of [base?.domain, value.domain]) {
    if (domain && !domains.some((item) => item.id === domain)) domains.push({ id: domain, name: domain });
  }
  const valid = validSettings(value) && !!value.name.trim() && !invalid && value.name.trim().length <= 200;
  async function save() {
    if (readOnly || lock.current || blocked || !valid) return;
    lock.current = true;
    setBusy(true);
    setConfirm(false);
    let accepted = false,
      sent = false;
    try {
      if (!init && base) {
        const actual = await api<Config>('/api/config', { query });
        if (describeChanges(base, actual).length) {
          config.setData(actual);
          setOrigin(actual);
          setNotice({ warning: true, text: '项目配置已变化，请核对差异再保存。' });
          return;
        }
      }
      const body = init ? { ...value, name: value.name.trim() } : changedFields(base!, value, keys);
      sent = true;
      const response = await api<{ status: string }>(init ? '/api/init' : '/api/config', {
        method: init ? 'POST' : 'PUT',
        query,
        body,
      });
      if (response.status !== 'success') throw new Error('服务未确认配置更新。');
      accepted = true;
      setBlocked(true);
      onProjectChanged();
      const read = await api<Config>('/api/config', { query });
      config.setData(read);
      if (describeChanges(read, value).length || read.name !== value.name.trim()) {
        setNotice({ warning: true, text: '已提交，当前值与提交内容不一致，请核对。' });
        return;
      }
      setDraft(undefined);
      setOrigin(undefined);
      setBlocked(false);
      setNotice({ text: init ? '项目已初始化。' : '配置已保存并核对。' });
    } catch (e) {
      setBlocked(sent && uncertain(e));
      setNotice({
        error: true,
        text: accepted ? '已提交，暂时无法核对。请先重新读取。' : sent ? writeError(e) : errorText(e),
      });
    } finally {
      lock.current = false;
      setBusy(false);
    }
  }
  return (
    <section className="panel">
      <header className="panel-header">
        <h2>{init ? '初始化新项目' : '项目与技术栈'}</h2>
        <div className="row">
          <code>{projectDir === '.' ? '服务启动目录' : projectDir}</code>
          {!init && value.frontend !== 'none' && <Button label="设计系统" size="sm" onClick={openDesign} />}
        </div>
      </header>
      <div className="panel-body stack">
        <p className="muted">
          目标平台决定软件运行在哪里。前端负责界面，后端处理业务和数据。
          {!init && '当前技术栈来自项目配置文件 fundev.yaml。'}
        </p>
        {!init && <LoadState {...config} retry={config.refresh} />}
        <LoadState {...catalog} retry={catalog.refresh} />
        {(config.data || init) && catalog.data && (
          <>
            {init ? (
              <FormLayout>
                <TextInput
                  label="项目名称"
                  value={value.name}
                  onChange={(name) => edit({ name })}
                  isRequired
                  isDisabled={busy}
                  status={
                    draft && !value.name.trim()
                      ? { type: 'error', message: '请输入项目名称' }
                      : value.name.trim().length > 200
                        ? { type: 'error', message: '名称最多 200 字符' }
                        : undefined
                  }
                />
                <div className="fields">
                  {choices.map(([k, label, items]) => (
                    <Selector
                      key={k}
                      label={label}
                      options={options(catalog.data?.[items])}
                      value={value[k]}
                      isDisabled={busy}
                      onChange={(next) => edit({ [k]: next })}
                    />
                  ))}
                </div>
              </FormLayout>
            ) : (
              <dl className="fields three">
                <Fact label="项目名称" value={config.data?.name} />
                <Fact label="版本" value={config.data?.version} />
                <Fact label="数据库" value={config.data?.database || '未指定'} />
                {choices.map(([k, label, items]) => (
                  <Fact
                    key={k}
                    label={label}
                    value={catalog.data?.[items].find((i) => i.id === value[k])?.name || value[k]}
                  />
                ))}
              </dl>
            )}
            <div className="project-context">
              <h3>业务与技术偏好</h3>
              <Selector
                label="业务领域"
                hasSearch
                options={domains.map((item) => ({ value: 'domain:' + item.id, label: item.name }))}
                value={'domain:' + value.domain}
                onChange={(id) => edit({ domain: id.slice('domain:'.length) })}
                isDisabled={busy || readOnly}
              />
              <p className="muted">
                影响调研检索和文档建议。{domainTips[value.domain] || '已保留项目中的自定义领域。'}
              </p>
            </div>
            <TextArea
              label="项目描述"
              description="写清楚谁在什么场景下使用这个项目，以及要完成什么任务。"
              rows={3}
              htmlMaxLength={5000}
              value={value.description}
              isDisabled={busy || readOnly}
              onChange={(description) => edit({ description })}
            />

            <Parameters
              value={value}
              languages={catalog.data.languages}
              suggestions={suggestedLanguages(value.frontend, value.backend)}
              onChange={edit}
              onInvalid={setInvalid}
              busy={busy || readOnly}
            />
            {!init && changes.map((line) => <p key={line}>{line}</p>)}
            <div className="actions">
              {draft && !blocked && (
                <Button
                  label="放弃更改"
                  isDisabled={busy}
                  onClick={() => {
                    setDraft(undefined);
                    setOrigin(undefined);
                    setInvalid(false);
                  }}
                />
              )}
              {!blocked && (
                <Button
                  variant="primary"
                  label={init ? '初始化项目' : '保存更改'}
                  isLoading={busy}
                  isDisabled={readOnly || !valid || (!init && (!changes.length || !!config.error)) || busy}
                  onClick={() => setConfirm(true)}
                />
              )}
            </div>
          </>
        )}
        <Feedback notice={notice} />
        {blocked && (
          <Button
            label="重新核对"
            onClick={async () => {
              try {
                const actual = await api<Config>('/api/config', { query });
                config.setData(actual);
                setOrigin(actual);
                setBlocked(false);
                setNotice({ text: '已读取当前配置，请核对差异。' });
              } catch (e) {
                setNotice({ error: true, text: errorText(e) });
              }
            }}
          />
        )}
        {confirm && (
          <Modal title={init ? '初始化项目' : '确认保存配置'} onClose={() => setConfirm(false)}>
            <p>
              {value.name} · {projectDir}
            </p>
            {changes.map((line) => (
              <p key={line}>{line}</p>
            ))}
            <Button
              variant="primary"
              label={init ? '确认初始化' : '确认保存'}
              onClick={() => void save()}
            />
          </Modal>
        )}
      </div>
    </section>
  );
}
