import { apiRequest } from './api'

export interface Conversation {
  conversation_id: string
  title: string
  created_at: string
  updated_at: string
}

export interface ConversationDetails extends Conversation {
  thread_id: string
}

export async function getConversations(): Promise<Conversation[]> {
  return apiRequest<Conversation[]>('/conversations/')
}

export async function createConversation(): Promise<ConversationDetails> {
  return apiRequest<ConversationDetails>('/conversations/', {
    method: 'POST',
  })
}

export async function getConversation(
  conversationId: string
): Promise<ConversationDetails> {
  return apiRequest<ConversationDetails>(`/conversations/${conversationId}`)
}

export async function deleteConversation(
  conversationId: string
): Promise<void> {
  await apiRequest<void>(`/conversations/${conversationId}`, {
    method: 'DELETE',
  })
}


export interface ConversationMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
  sources: {
    title: string
    url: string
    source_type: string
    source_metadata?: Record<string, unknown>
  }[]
}

export async function getConversationMessages(
  conversationId: string
): Promise<ConversationMessage[]> {
  return apiRequest<ConversationMessage[]>(
    `/conversations/${conversationId}/messages`
  )
}