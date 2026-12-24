import { Component, type ReactNode } from 'react';
export class Boundary extends Component<{ children: ReactNode }, { error: boolean }> {
  state = { error: false };
  static getDerivedStateFromError() {
    return { error: true };
  }
  render() {
    return this.state.error ? (
      <section className="panel stack" role="alert">
        <h2>界面加载失败</h2>
        <p>请检查本机服务。重新加载前请保存其他页面的输入。</p>
        <button type="button" onClick={() => location.reload()}>
          重新加载
        </button>
      </section>
    ) : (
      this.props.children
    );
  }
}
