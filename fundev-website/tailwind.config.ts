/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：Tailwind CSS 配置
 * 作用：定义设计系统颜色 token、字体、间距扩展
 * 创建时间：2026-03-08
 * 最后修改：2026-03-08
 */
import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './app/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './lib/**/*.{ts,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        'bg-primary': '#f4f8fd',
        'bg-secondary': '#ffffff',
        'bg-tertiary': '#eaf3fc',
        'bg-elevated': '#deebf8',
        'accent-blue': '#245bd3',
        'accent-blue-hover': '#174bb9',
        'text-primary': '#142439',
        'text-secondary': '#31455e',
        'text-muted': '#526782',
        'border-default': '#ccdaea',
        'border-muted': '#dce4ef',
        'border-emphasis': '#245bd3',
        'status-green': '#15684f',
        'status-red': '#9b2432',
        'status-yellow': '#865311',
        'status-blue': '#245bd3',
        'terminal-surface': '#0e223c',
        'terminal-header': '#172e49',
        'terminal-border': '#385671',
        'terminal-ink': '#eef5ff',
        'terminal-secondary': '#c4d5e9',
        'terminal-muted': '#a8bed5',
        'terminal-blue': '#8fd6fd',
        'terminal-green': '#8ae5b2',
      },
      fontFamily: {
        sans: ['var(--font-inter)', 'PingFang SC', 'Microsoft YaHei UI', 'Microsoft YaHei', 'Noto Sans SC', 'system-ui', 'sans-serif'],
        mono: ['var(--font-jetbrains)', 'PingFang SC', 'Microsoft YaHei', 'Menlo', 'monospace'],
      },
      animation: {
        'marquee': 'marquee 40s linear infinite',
        'marquee2': 'marquee2 40s linear infinite',
        'scroll': 'scroll 50s linear infinite',
        'fade-up': 'fadeUp 0.6s ease forwards',
        'blink': 'blink 1s step-end infinite',
      },
      keyframes: {
        marquee: {
          '0%': { transform: 'translateX(0%)' },
          '100%': { transform: 'translateX(-100%)' },
        },
        marquee2: {
          '0%': { transform: 'translateX(100%)' },
          '100%': { transform: 'translateX(0%)' },
        },
        scroll: {
          '0%': { transform: 'translateX(0)' },
          '100%': { transform: 'translateX(-50%)' },
        },
        fadeUp: {
          '0%': { opacity: '0', transform: 'translateY(16px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        blink: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0' },
        },
      },
    },
  },
  plugins: [],
};

export default config;
