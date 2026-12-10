// Wraps every page, so the chat panel and its state survive navigation between docs.
import React from 'react';
import {ChatProvider} from '@site/src/components/ChatPanel/ChatContext';
import ChatPanel from '@site/src/components/ChatPanel';

export default function Root({children}) {
  return (
    <ChatProvider>
      {children}
      <ChatPanel />
    </ChatProvider>
  );
}
