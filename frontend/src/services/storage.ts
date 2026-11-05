import { createSeedState } from '@/data/seed'
import type { AppState } from '@/types'

const KEY = 'bni-ai-amen-invest-v1'
const SESSION_KEY = 'bni-ai-amen-invest-session'

export function loadState(): AppState {
  try {
    const raw = localStorage.getItem(KEY)
    if (!raw) {
      const seed = createSeedState()
      saveState(seed)
      return seed
    }
    const parsed = JSON.parse(raw) as AppState
    const sessionFromMemory = parsed.rememberMe
      ? parsed.sessionUserId
      : sessionStorage.getItem(SESSION_KEY)
    return { ...parsed, sessionUserId: sessionFromMemory }
  } catch {
    const seed = createSeedState()
    saveState(seed)
    return seed
  }
}

export function saveState(state: AppState) {
  const persisted: AppState = {
    ...state,
    sessionUserId: state.rememberMe ? state.sessionUserId : null,
  }
  localStorage.setItem(KEY, JSON.stringify(persisted))
  if (state.sessionUserId && !state.rememberMe) {
    sessionStorage.setItem(SESSION_KEY, state.sessionUserId)
  } else if (!state.sessionUserId) {
    sessionStorage.removeItem(SESSION_KEY)
  }
}

export function resetState(): AppState {
  sessionStorage.removeItem(SESSION_KEY)
  const seed = createSeedState()
  saveState(seed)
  return seed
}
