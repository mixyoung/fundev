try {
  const mode = localStorage.getItem('fundevTheme');
  if (mode === 'light' || mode === 'dark') document.documentElement.dataset.theme = mode;
} catch { /* Browser storage can be disabled. Follow the operating system. */ }
