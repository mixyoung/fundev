import { FileText, Layers, PanelTop, ChevronRight } from 'lucide-react';
import { Button } from '@astryxdesign/core/Button';
import { LoadState, Pill } from '../common';
import { useApi } from '../resources';
import {
  coreDocuments,
  projectDocuments,
  timeLabel,
  type Artifact,
  type PipelineSummary,
} from '../workflow';

const guides = [
  [FileText, '核对目标用户、功能范围和验收条件。'],
  [Layers, '核对技术选型、系统边界和数据流向。'],
  [PanelTop, '核对页面结构、关键交互和异常状态。'],
] as const;

export default function Documents({
  projectDir,
  revision,
  read,
  review,
  readOnly,
}: {
  projectDir: string;
  revision: number;
  read: (item: Artifact) => void;
  review: () => void;
  readOnly: boolean;
}) {
  const project = useApi<{ pipeline_summary: PipelineSummary }>(
    '/api/workflow/summary',
    { project_dir: projectDir },
    30000,
    revision,
  );
  const summary = project.data?.pipeline_summary;
  const binding = summary?.docs_gate?.artifact_binding;
  const docs = coreDocuments(binding, projectDocuments(binding));
  const count = docs.filter((doc) => doc.artifact).length;
  const decision = summary?.docs_confirmation;
  const approved =
    decision?.status === 'confirmed' &&
    summary?.stages.some((s) => (s.canonical_id || s.id) === 'docs_confirm' && s.status === 'completed');
  const status = approved
    ? 'confirmed'
    : decision?.status === 'revision_requested'
      ? 'revision_requested'
      : 'pending_review';
  return (
    <section className="panel">
      <header className="panel-header">
        <h2>当前项目的核心文档</h2>
        <span className="muted">已绑定 {count} / 3</span>
      </header>
      <LoadState {...project} retry={project.refresh} />
      {summary && !project.error && (
        <>
          <div className="panel-body stack compact">
            <div className="row">
              <Pill status={status} />
              <strong>
                {approved
                  ? '暂无待审文档'
                  : count !== 3
                    ? '请在开发工具中补齐文档'
                    : decision?.status === 'confirmed'
                      ? '当前文档需要重新核对'
                      : status === 'revision_requested'
                        ? '已要求修改，请核对修订内容'
                        : '请逐份审阅后提交决定'}
              </strong>
              {decision?.updated_at && (
                <span className="muted">上次决定 · {timeLabel(decision.updated_at)}</span>
              )}
            </div>
            <p className="muted">
              这里展示当前项目绑定的版本，不随历史运行切换。三份文档一起确认，前端预览单独确认。
            </p>
            {decision?.comment && <p>上次意见 · {decision.comment}</p>}
          </div>
          {docs.map(({ id, title, artifact }, index) => {
            const [Icon, guide] = guides[index];
            return (
              <button
                type="button"
                key={id}
                className="file-row"
                disabled={!artifact || readOnly}
                onClick={() => artifact && read(artifact)}
              >
                <Icon size={20} />
                <span>
                  <strong>{title}</strong>
                  <small>{guide}</small>
                  <small>{artifact?.relative_path || '尚未绑定'}</small>
                </span>
                {artifact && <ChevronRight size={16} />}
              </button>
            );
          })}
          <footer className="row between">
            <p className="muted">
              {readOnly ? '获得本机授权后即可阅读文件、提交决定。' : '提交前请核对当前文件范围。'}
            </p>
            <Button
              label={approved ? '查看确认记录' : '查看并提交审阅意见'}
              onClick={review}
              isDisabled={!count}
              variant={approved ? 'secondary' : 'primary'}
            />
          </footer>
        </>
      )}
    </section>
  );
}
