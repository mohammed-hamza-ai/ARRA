import { apiRequest } from './api'

export interface Session {
  session_id: string
  conversation_count: number
  message_count: number
}

export function initializeSession(): Promise<Session> {
  return apiRequest<Session>('/session/')
}