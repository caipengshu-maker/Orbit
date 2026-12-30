'use strict'
// The parent test supplies a fresh profile and two synthetic requests only.
// This file must never be used as the application's main process entry point.
const { app } = require('electron')
if (!process.argv.includes('--orbit-window-test') || !app.commandLine.hasSwitch('user-data-dir')) app.exit(2)
process.env.ORBIT_TEST_HIDDEN = '1'
app.on('browser-window-created', (_event, win) => {
  const wc = win.webContents
  wc.once('did-finish-load', () => wc.executeJavaScript(`(() => {
    const root = document.documentElement
    const observer = new MutationObserver(() => {
      if (!root.dataset.ready || document.querySelector('#prompt').hidden) return
      const summary = document.querySelector('#summary').textContent
      if (summary === '允许查看构建状态' && root.dataset.state === 'requesting_approval') {
        const button = document.querySelector('#answers button[data-option="approve"]')
        if (button?.textContent === '仅允许一次') button.click()
      }
      if (summary === '选择语言' && root.dataset.state === 'waiting_for_input') {
        const button = document.querySelector('#answers button[data-option="o2"]')
        if (button?.textContent === '英文') button.click()
      }
    })
    observer.observe(root, { attributes: true, attributeFilter: ['data-ready','data-state'] })
  })()`))
})
require('../../companion/desktop/main.cjs')
