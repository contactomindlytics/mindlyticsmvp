import React from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import './index.css'
import AppRouter from './router'
import QueryProvider from './app/providers/QueryProvider'
import AuthProvider from './app/providers/AuthProvider'
import ThemeProvider from './app/providers/ThemeProvider'
import CommandPalette from './components/CommandPalette'

createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryProvider>
      <AuthProvider>
        <ThemeProvider>
          <BrowserRouter>
            <AppRouter />
            <CommandPalette />
          </BrowserRouter>
        </ThemeProvider>
      </AuthProvider>
    </QueryProvider>
  </React.StrictMode>
)