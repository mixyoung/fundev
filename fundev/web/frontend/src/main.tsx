import './theme/tokens.css';
import './style.css';
import { StrictMode, useEffect, useState } from 'react';
import { Boundary } from './components/Boundary';
import { createRoot } from 'react-dom/client';
import { Theme } from '@astryxdesign/core/theme';
import { neutralTheme } from '@astryxdesign/theme-neutral/built';
import { InternationalizationProvider } from '@astryxdesign/core/i18n';
import zh from '@astryxdesign/core/locales/zh-CN.generated.js';
import { Workspace } from './layouts/Workspace';
import { pairFromTerminal } from './api';

const messages = { 'zh-CN': zh };
export type Mode = 'system' | 'light' | 'dark';
function initialMode(): Mode {
  const value = document.documentElement.dataset.theme;
  return value === 'light' || value === 'dark' ? value : 'system';
}

function App() {
  const [mode, setMode] = useState<Mode>(initialMode);
  useEffect(() => {
    try {
      localStorage.setItem('fundevTheme', mode);
    } catch {
      /* session only */
    }
  }, [mode]);
  return (
    <InternationalizationProvider locale="zh-CN" messages={messages}>
      <Theme theme={neutralTheme} mode={mode}>
        <Workspace mode={mode} setMode={setMode} />
      </Theme>
    </InternationalizationProvider>
  );
}
void pairFromTerminal().then(() =>
  createRoot(document.getElementById('root')!).render(
    <StrictMode>
      <Boundary>
        <App />
      </Boundary>
    </StrictMode>,
  ),
);
