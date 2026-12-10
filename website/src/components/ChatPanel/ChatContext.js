import React, {createContext, useContext, useState} from 'react';

const ChatContext = createContext({open: false, setOpen: () => {}});

export function ChatProvider({children}) {
  const [open, setOpen] = useState(false);
  return <ChatContext.Provider value={{open, setOpen}}>{children}</ChatContext.Provider>;
}

export const useChat = () => useContext(ChatContext);
