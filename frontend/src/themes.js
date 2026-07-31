/**
 * 定稿模板：剧场节目单（国风）
 * 宣纸 + 朱砂 + 竖排侧栏 + 界画四角
 */

export const themes = {
  xuan: {
    id: 'xuan',
    label: '剧场节目单',
    tagline: '宣纸节目单 · 舞台开幕',
    vars: {
      '--paper': '#f3efe6',
      '--paper-warm': '#e8e0d0',
      '--ink': '#1c1814',
      '--ink-soft': '#5a5248',
      '--cinnabar': '#8f3535',
      '--cinnabar-deep': '#6e2828',
      '--stone': '#3a555c',
      '--panel-dark': '#12100e',
      '--line': 'rgba(28, 24, 20, 0.13)',
      '--side-opacity': '0.36',
    },
    side: { cover: ['以舞逐梦', '金榜题名'] },
  },
}

export const DEFAULT_THEME = 'xuan'

export function applyTheme(id = DEFAULT_THEME) {
  const theme = themes[id] || themes[DEFAULT_THEME]
  const root = document.documentElement
  root.dataset.theme = theme.id
  Object.entries(theme.vars).forEach(([k, v]) => root.style.setProperty(k, v))
  return theme
}
