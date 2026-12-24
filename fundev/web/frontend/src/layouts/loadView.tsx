import { useEffect, useState, type ComponentType } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { LoadState } from '../common';

// Route chunks are local files. Render immediately on import instead of holding
// the previous fallback across a rapid sequence of short navigations.
export function loadView<P extends object>(load: () => Promise<{ default: ComponentType<P> }>) {
  let pending: ReturnType<typeof load> | undefined;
  let resolved: ComponentType<P> | undefined;

  return function LocalView(props: P) {
    const [View, setView] = useState(() => resolved);
    const [failed, setFailed] = useState(false);
    useEffect(() => {
      if (View || failed) return;
      let active = true;
      pending ??= load();
      pending.then(
        ({ default: component }) => {
          resolved = component;
          if (active) setView(() => component);
        },
        () => {
          pending = undefined;
          if (active) setFailed(true);
        },
      );
      return () => {
        active = false;
      };
    }, [View, failed]);

    if (failed)
      return (
        <div role="alert" className="row">
          无法加载本地页面，请检查服务。
          <Button label="重新加载页面模块" onClick={() => setFailed(false)} />
        </div>
      );
    return View ? <View {...props} /> : <LoadState loading />;
  };
}
