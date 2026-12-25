import { FileText } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, archiveBytes, errorText } from '../api';
import { DocumentContent, readDocument } from '../document';
import { LoadState } from '../common';
import type { Artifact } from '../workflow';

export default function DocumentReview({
  item,
  projectDir,
  runId,
}: {
  item: Artifact;
  projectDir: string;
  runId?: string;
}) {
  const [data, setData] = useState<{ body?: string; error?: string }>({});
  const [retry, setRetry] = useState(0);
  const path = item.relative_path;

  useEffect(() => {
    const controller = new AbortController();
    setData({});
    const body = runId
      ? archiveBytes(
          '/api/workflow/artifacts/' + encodeURIComponent(runId) + '/archive',
          { project_dir: projectDir },
          controller.signal,
        ).then((bytes) => readDocument(bytes, path))
      : api<{ body: string }>('/api/workflow/document', {
          query: { project_dir: projectDir, name: item.name },
          signal: controller.signal,
        }).then((response) => response.body);
    void body
      .then((text) => {
        if (!controller.signal.aborted) setData({ body: text });
      })
      .catch((error) => {
        if (!controller.signal.aborted) setData({ error: errorText(error) });
      });
    return () => controller.abort();
  }, [path, item.name, projectDir, runId, retry]);

  return (
    <div className="stack">
      <div className="document-path">
        <FileText aria-hidden="true" /> <code>{path}</code>
      </div>
      <LoadState
        loading={data.body === undefined && !data.error}
        error={data.error}
        retry={() => setRetry(retry + 1)}
      />
      {data.body !== undefined && <DocumentContent text={data.body} />}
    </div>
  );
}
