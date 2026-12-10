// Registers the custom navbar item type used in docusaurus.config.js.
import ComponentTypes from '@theme-original/NavbarItem/ComponentTypes';
import AskDocsButton from '@site/src/components/ChatPanel/AskDocsButton';

export default {
  ...ComponentTypes,
  'custom-askDocs': AskDocsButton,
};
