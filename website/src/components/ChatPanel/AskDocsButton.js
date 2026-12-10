import React from 'react';
import {useChat} from './ChatContext';
import styles from './styles.module.css';

// Rendered in the navbar via {type: 'custom-askDocs'} in docusaurus.config.js
export default function AskDocsButton() {
  const {open, setOpen} = useChat();
  return (
    <button
      type="button"
      className={styles.navButton}
      aria-expanded={open}
      onClick={() => setOpen(!open)}>
      ✦ Ask the docs
    </button>
  );
}
