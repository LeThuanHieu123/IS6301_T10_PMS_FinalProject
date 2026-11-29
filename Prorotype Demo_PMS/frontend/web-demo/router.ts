// Web copy: the claude.ai artifact page keeps its own address, so the screens move in memory (no URL, no server
// behind deep links). vite.web.config.ts sends every `import … from 'react-router'` of the app here.
export * from 'react-router'
export { MemoryRouter as BrowserRouter } from 'react-router'
