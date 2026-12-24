import { unzipSync } from 'fflate';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

export function readDocument(bytes: Uint8Array, relativePath: string) {
  if (/^([a-z]:|[\\/])/i.test(relativePath) || relativePath.split(/[\\/]/).includes('..'))
    throw new Error('文档路径超出项目范围。');
  const maximumBytes = 8 * 1024 * 1024;
  let oversized = false;
  const entry = unzipSync(bytes, {
    filter: ({ name, originalSize }) => {
      if (name !== relativePath) return false;
      oversized = originalSize > maximumBytes;
      return !oversized;
    },
  })[relativePath];
  if (oversized) throw new Error('文档超过 8 MiB 预览上限，请下载交付物后查阅。');
  if (!(entry instanceof Uint8Array)) throw new Error('交付物压缩包不含该文档，请刷新文档列表。');
  return new TextDecoder().decode(entry);
}

export function DocumentContent({ text }: { text: string }) {
  return (
    <div className="markdown">
      {text.trim() ? (
        <Markdown
          skipHtml
          remarkPlugins={[remarkGfm]}
          components={{
            img: ({ alt }) => <span className="media-placeholder">图片 · {alt || '未提供替代文字'}</span>,
            a: ({ href, children }) =>
              href && /^(https?:\/\/|mailto:)/i.test(href) ? (
                <a href={href} target="_blank" rel="noopener noreferrer">
                  {children}
                </a>
              ) : (
                <span>{children}</span>
              ),
          }}
        >
          {text}
        </Markdown>
      ) : (
        <p className="empty">文档内容为空。</p>
      )}
    </div>
  );
}
