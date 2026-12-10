// @ts-check
const {themes: prismThemes} = require('prism-react-renderer');

/** @type {import('@docusaurus/types').Config} */
module.exports = {
  title: 'Engineering Docs',
  tagline: 'Architecture and project documentation',
  url: process.env.SITE_URL || 'http://localhost:3000',
  baseUrl: '/',
  onBrokenLinks: 'throw',

  // Read by the chat panel. Set CHAT_API_URL at build time for other environments.
  customFields: {
    chatApiUrl: process.env.CHAT_API_URL || 'http://localhost:8000',
  },

  presets: [
    [
      'classic',
      {
        docs: {
          routeBasePath: '/docs', // keep in sync with DOCS_ROUTE_BASE in the backend
          sidebarPath: require.resolve('./sidebars.js'),
        },
        blog: false,
      },
    ],
  ],

  themeConfig: {
    navbar: {
      title: 'Engineering Docs',
      items: [
        {type: 'docSidebar', sidebarId: 'docs', label: 'Docs', position: 'left'},
        // Custom navbar item registered in src/theme/NavbarItem/ComponentTypes.js
        {type: 'custom-askDocs', position: 'right'},
      ],
    },
    docs: {sidebar: {hideable: true, autoCollapseCategories: false}},
    prism: {theme: prismThemes.github, darkTheme: prismThemes.dracula},
  },
};
