import React, { useState, useEffect } from 'react'
import { Menu, X } from 'lucide-react'
import AIChat from '../../components/ai/AIChat'
import ConversationSidebar from '../../components/ai/ConversationSidebar'
import LoadingSpinner from '../../components/common/LoadingSpinner'
import { ragService } from '../../services/ragService'

export default function AILearningAssistantPage() {
  const [conversations, setConversations] = useState([])
  const [activeConvId, setActiveConvId] = useState(null)
  const [messages, setMessages] = useState([])
  const [showSidebar, setShowSidebar] = useState(() => (typeof window !== 'undefined' ? window.innerWidth >= 768 : true))
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadConversations()
  }, [])

  const loadConversations = async () => {
    try {
      const list = await ragService.getConversations()
      const capped = Array.isArray(list) ? list.slice(0, 5) : []
      setConversations(capped)
      if (capped.length > 0) {
        await loadConversation(capped[0].id)
      }
    } catch {
      setConversations([])
    } finally {
      setLoading(false)
    }
  }

  const loadConversation = async (id) => {
    setActiveConvId(id)
    try {
      const data = await ragService.getConversation(id)
      setMessages(data?.messages || [])
    } catch {
      setMessages([])
    }
  }

  const handleNew = async () => {
    try {
      const conv = await ragService.createConversation()
      if (conv) {
        setConversations(prev => [conv, ...prev].slice(0, 5))
        setActiveConvId(conv.id)
        setMessages([])
      }
    } catch {}
  }

  const handleDeleted = (id) => {
    setConversations(prev => prev.filter(c => c.id !== id))
    if (activeConvId === id) {
      setActiveConvId(null)
      setMessages([])
    }
  }

  const handleRenamed = (id, title) => {
    setConversations(prev => prev.map(c => c.id === id ? { ...c, title } : c))
  }

  if (loading) return <div className="flex justify-center items-center h-96"><LoadingSpinner /></div>

  return (
    <div className="relative flex h-[calc(100vh-4rem)] -m-4 sm:-m-6 lg:-m-8 overflow-hidden">
      {/* Mobile backdrop when sidebar open */}
      {showSidebar && (
        <div className="fixed inset-0 bg-black/40 z-20 md:hidden" onClick={() => setShowSidebar(false)} />
      )}
      {/* Sidebar */}
      <div className={`fixed md:static inset-y-0 left-0 z-30 flex-shrink-0 bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 transition-all duration-200 overflow-hidden ${showSidebar ? 'w-64 translate-x-0' : 'w-0 -translate-x-full md:translate-x-0'}`}>
        <div className="h-full p-4 w-64">
          <div className="flex items-center justify-between mb-4 px-1">
            <h2 className="text-sm font-semibold text-slate-800 dark:text-white">Conversations</h2>
            <span className="text-[10px] font-medium px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400">
              Max 5
            </span>
          </div>
          <ConversationSidebar
            conversations={conversations}
            activeId={activeConvId}
            onSelect={loadConversation}
            onNew={handleNew}
            onDeleted={handleDeleted}
            onRenamed={handleRenamed}
          />
        </div>
      </div>

      {/* Main Chat */}
      <div className="flex-1 flex flex-col min-w-0 bg-slate-50 dark:bg-[#0c051a]">
        {/* Header */}
        <div className="flex items-center gap-3 px-6 py-4 border-b border-slate-200 dark:border-nightviolet-800/40 bg-white/90 dark:bg-[#110724]/90 backdrop-blur-md flex-shrink-0">
          <button onClick={() => setShowSidebar(s => !s)} className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-nightviolet-800/60 text-slate-500 dark:text-purple-300 transition-colors">
            {showSidebar ? <X size={18} /> : <Menu size={18} />}
          </button>
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-dragonfruit-600 via-pink-600 to-nightviolet-600 flex items-center justify-center text-white text-sm font-bold shadow-md shadow-dragonfruit-600/30">
              AI
            </div>
            <div>
              <h1 className="text-base font-bold text-slate-900 dark:text-white">AI Learning Assistant</h1>
              <p className="text-xs text-slate-400 dark:text-purple-300/70">Ask anything from your study materials</p>
            </div>
          </div>
        </div>

        {/* Chat Area */}
        <div className="flex-1 overflow-hidden">
          <AIChat
            conversationId={activeConvId}
            messages={messages}
          />
        </div>
      </div>
    </div>
  )
}
