import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { Toaster } from 'sonner'
import { App } from './App'
import { AppStoreProvider } from './hooks/useAppStore'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <AppStoreProvider>
        <App />
        <Toaster richColors closeButton position="top-right" />
      </AppStoreProvider>
    </BrowserRouter>
  </React.StrictMode>,
)
