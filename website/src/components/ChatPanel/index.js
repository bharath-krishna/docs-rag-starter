import React, {useEffect, useRef, useState} from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import ReactMarkdown from 'react-markdown';
import {useChat} from './ChatContext';
import styles from './styles.module.css';

const SUGGESTIONS = [
  'Which documents describe the system architecture?',
  'Summarize the payments project',
  'How do services authenticate with each other?',
];

// Internal links (/docs/...) navigate inside the SPA; external ones open normally.
function MdLink({href = '', children}) {
  return href.startsWith('/') ? <Link to={href}>{children}</Link> : <a href={href} target="_blank" rel="noreferrer">{children}</a>;
}

// Reads the backend's Server-Sent Events stream from a POST request.
async function streamChat(apiUrl, body, {onSources, onToken, signal}) {
  const res = await fetch(`${apiUrl}/chat`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body),
    signal,
  });
  if (!res.ok) throw new Error(`Chat API returned ${res.status}`);
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  for (;;) {
    const {value, done} = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, {stream: true});
    let idx;
    while ((idx = buffer.indexOf('\n\n')) !== -1) {
      const raw = buffer.slice(0, idx);
      buffer = buffer.slice(idx + 2);
      const event = /^event: (.*)$/m.exec(raw)?.[1];
      const data = JSON.parse(/^data: (.*)$/m.exec(raw)?.[1] ?? 'null');
      if (event === 'sources') onSources(data);
      else if (event === 'token') onToken(data.t);
    }
  }
}

export default function ChatPanel() {
  const {open, setOpen} = useChat();
  const {siteConfig} = useDocusaurusContext();
  const apiUrl = siteConfig.customFields.chatApiUrl;
  const [messages, setMessages] = useState([]); // {role, content, sources?}
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const abortRef = useRef(null);
  const listRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    if (open) inputRef.current?.focus();
    const onKey = (e) => e.key === 'Escape' && setOpen(false);
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, setOpen]);

  useEffect(() => {
    listRef.current?.scrollTo({top: listRef.current.scrollHeight});
  }, [messages]);

  const updateLast = (fn) =>
    setMessages((m) => [...m.slice(0, -1), fn(m[m.length - 1])]);

  async function ask(question) {
    if (!question.trim() || busy) return;
    const history = messages.map(({role, content}) => ({role, content}));
    setMessages((m) => [...m, {role: 'user', content: question}, {role: 'assistant', content: '', sources: []}]);
    setInput('');
    setBusy(true);
    abortRef.current = new AbortController();
    try {
      await streamChat(apiUrl, {question, history}, {
        signal: abortRef.current.signal,
        onSources: (sources) => updateLast((msg) => ({...msg, sources})),
        onToken: (t) => updateLast((msg) => ({...msg, content: msg.content + t})),
      });
    } catch (e) {
      if (e.name !== 'AbortError') updateLast((msg) => ({...msg, content: `Couldn't reach the docs assistant (${e.message}).`}));
    } finally {
      setBusy(false);
    }
  }

  if (!open) return null;

  return (
    <div className={styles.panel} role="dialog" aria-label="Ask the docs">
      <div className={styles.header}>
        <strong>Ask the docs</strong>
        <div>
          {messages.length > 0 && (
            <button className={styles.ghost} onClick={() => { abortRef.current?.abort(); setMessages([]); }}>
              New chat
            </button>
          )}
          <button className={styles.ghost} aria-label="Close" onClick={() => setOpen(false)}>✕</button>
        </div>
      </div>

      <div className={styles.messages} ref={listRef}>
        {messages.length === 0 && (
          <div className={styles.empty}>
            <p>Find documents, get summaries, or ask how something works.</p>
            {SUGGESTIONS.map((s) => (
              <button key={s} className={styles.suggestion} onClick={() => ask(s)}>{s}</button>
            ))}
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={m.role === 'user' ? styles.user : styles.assistant}>
            {m.role === 'user' ? m.content : (
              <>
                <ReactMarkdown components={{a: MdLink}}>{m.content || (busy && i === messages.length - 1 ? '…' : '')}</ReactMarkdown>
                {m.sources?.length > 0 && (
                  <div className={styles.sources}>
                    <span>Sources</span>
                    {m.sources.slice(0, 5).map((s) => (
                      <Link key={s.url} to={s.url} className={styles.source}>
                        {s.title}{s.heading && s.heading !== s.title ? ` › ${s.heading}` : ''}
                      </Link>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>
        ))}
      </div>

      <form className={styles.form} onSubmit={(e) => { e.preventDefault(); ask(input); }}>
        <input
          ref={inputRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about any document…"
          disabled={busy}
        />
        <button type="submit" disabled={busy || !input.trim()}>Send</button>
      </form>
    </div>
  );
}
