// Exercise the actual popup rendering code with synthetic settings and a fake DOM.
// Never read or change an installed browser's profile.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const root = require('node:path').resolve(__dirname, '..');

const paths = [
  ['ChromiumExtension/popup/popup.js', 'ChromiumExtension/popup/popup.html', 'ChromiumExtension/background/service-worker.js'],
  ['FirefoxExtension/popup/popup.js', 'FirefoxExtension/popup/popup.html', 'FirefoxExtension/background/service-worker.js'],
  ['SafariExtension/Resources/popup.js', 'SafariExtension/Resources/popup.html', 'SafariExtension/Resources/background.js']
];
async function verify([popupPath, htmlPath, workerPath]) {
  const read = path => fs.readFileSync(require('node:path').join(root, path), 'utf8');
  const source = read(popupPath);
  const html = read(htmlPath);
  const worker = read(workerPath);
  assert.doesNotMatch(source + html + worker, /selectSiteStrategy|selectSiteSourceBrowser|UPDATE_SITE_STRATEGY|UPDATE_SITE_SOURCE_BROWSER/);
  assert.match(html, /<span id="siteStrategyValue"/);
  assert.match(html, /<span id="siteSourceBrowserValue"/);
  assert.match(worker, /settings\.browserDataSyncStrategy = raw\.browserDataSyncStrategy \?\? null/);
  assert.match(worker, /settings\.stateSourceBrowser = raw\.stateSourceBrowser \?\? null/);
  const messages = [];
  const elements = new Map();
  const get = id => {
    if (!elements.has(id)) elements.set(id, { style: {}, dataset: {}, textContent: '', checked: false, disabled: false });
    return elements.get(id);
  };
  let settings, url;
  const noop = () => {};
  const sandbox = {
    URL, document: { getElementById: get },
    chrome: {
      storage: { local: { get: async () => ({ appSettings: settings, currentBrowserId: 'chrome' }) } },
      tabs: { query: (_, cb) => cb(url ? [{ url }] : []) },
      runtime: { sendMessage: message => messages.push(message) }
    },
    applyAppLanguage: async () => {}, hasFeaturePermissions: async () => true,
    localizedMessage: key => key, displayBrowserName: (id, detail) => detail?.displayName || id,
    renderOpenInBrowsers: noop, renderConfiguredFeature: noop, detectCurrentBrowserId: () => 'safari',
    STATE_SYNC_PERMISSIONS: [], TAB_SHARING_PERMISSIONS: [],
    ...Object.fromEntries(['bookmarkSyncRow','stateSyncRow','tabSharingRow','routerDefaultContainer',
      'toggleBookmarkSync','toggleStateSync','toggleTabSharing','btnSetRouterDefault','textIsRouterDefault',
      'btnGrantStateSyncPermission','btnGrantTabSharingPermission'].map(k => [k,null]))
  };
  const start = source.indexOf('function normalizeStateSyncHost(');
  const end = source.indexOf('\nif (toggleBookmarkSync)', start);
  assert(start >= 0 && end > start);
  vm.runInNewContext(source.slice(start, end), sandbox, { filename: popupPath });
  const base = {
    stateSyncEnabled: true, websiteListPolicy: 'allow_list',
    browserDataSyncStrategy: 'primary_wins', stateSourceBrowser: 'aside',
    installedBrowsers: ['safari', 'aside', 'chrome'],
    installedBrowserDetails: [{ id:'aside', displayName:'Aside' }],
    websiteSettings: [{ domain:'example.test' }]
  };
  async function render(overrides = {}, page = 'https://example.test/foo') {
    settings = { ...base, ...overrides };
    url = page;
    elements.clear();
    await sandbox.loadSettings();
    return {
      strategyVisible: get('siteStrategyRow').style.display === 'flex',
      strategy: get('siteStrategyValue').textContent,
      sourceVisible: get('siteSourceBrowserRow').style.display === 'flex',
      source: get('siteSourceBrowserValue').textContent,
      toggle: get('toggleSiteSync').checked,
      domain: get('toggleSiteSync').dataset.domain,
      syncNow: get('btnSyncSiteNow').style.display === 'block',
      siteVisible: get('siteSyncSection').style.display === 'block'
    };
  }
  let shown = await render();
  assert.equal(shown.strategy, 'strategyPrimaryWins');
  assert.equal(shown.source, 'Aside', 'inherit App source, never the first installed browser');
  assert.equal(shown.sourceVisible, true);
  assert.equal(shown.toggle, true);
  assert.equal(shown.syncNow, true);
  shown = await render({ websiteSettings: [{ domain:'example.test', strategy:'primary_wins', sourceBrowser:'chrome' }] });
  assert.equal(shown.source, 'chrome');
  shown = await render({ websiteSettings: [{ domain:'example.test', strategy:'latest_wins', sourceBrowser:'chrome' }] });
  assert.equal(shown.strategy, 'strategyLatestWins');
  assert.equal(shown.sourceVisible, false);
  shown = await render({ websiteListPolicy:'block_list', websiteSettings:[] });
  assert.equal(shown.strategy, 'strategyPrimaryWins');
  assert.equal(shown.source, 'Aside');
  shown = await render({ websiteListPolicy:'block_list', websiteSettings:[{domain:'example.test'}] });
  assert.equal(shown.strategyVisible, false);
  assert.equal(shown.syncNow, false);
  shown = await render({ websiteSettings:[] });
  assert.equal(shown.strategyVisible, false);
  shown = await render({ syncDisabledDomains:['example.test'] }, 'https://sub.example.test');
  assert.equal(shown.strategyVisible, false);
  assert.equal(shown.toggle, false);
  shown = await render({ websiteSettings:[{domain:' LOGIN.EXAMPLE.TEST ',strategy:'latest_wins'}] },'https://login.example.test');
  assert.equal(shown.strategy, 'strategyLatestWins');
  assert.equal(shown.domain, ' LOGIN.EXAMPLE.TEST ');
  shown = await render({ browserDataSyncStrategy:undefined, stateSourceBrowser:undefined });
  assert.equal(shown.strategy, '—', 'older App must not produce a fake default');
  assert.equal(shown.sourceVisible, false);
  shown = await render({ stateSourceBrowser:undefined });
  assert.equal(shown.source, '—');
  shown = await render({ stateSyncEnabled:false });
  assert.equal(shown.siteVisible, false);
  shown = await render({}, 'about:blank');
  assert.equal(shown.strategyVisible, false);
  assert.equal(messages.length, 0, 'rendering must never write strategy settings');
  console.log('PASS:', popupPath);
}

(async () => {
  for (const pathsForBrowser of paths) await verify(pathsForBrowser);
})().catch(error => { console.error(error); process.exitCode = 1; });
