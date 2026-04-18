import { useState } from 'react';
import Navbar from './components/Navbar';
import BookGrid from './components/BookGrid';
import QAInterface from './components/QAInterface';

/**
 * App — Main application shell with tab-based navigation.
 */
export default function App() {
  const [activeTab, setActiveTab] = useState('books');

  return (
    <div className="min-h-screen bg-surface-base relative">
      {/* Ambient background glows */}
      <div className="ambient-glow" />
      <div className="ambient-glow-secondary" />

      {/* Navigation */}
      <Navbar activeTab={activeTab} onTabChange={setActiveTab} />

      {/* Main Content */}
      <main className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-24 pb-12">
        {activeTab === 'books' && <BookGrid />}
        {activeTab === 'ask' && <QAInterface />}
      </main>

      {/* Footer */}
      <footer className="relative z-10 border-t border-surface-border py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex items-center justify-between">
          <p className="text-xs text-text-muted">
            © 2025 Book Intelligence Platform • Powered by RAG
          </p>
          <div className="flex items-center gap-4">
            <span className="text-xs text-text-muted">Django + ChromaDB + React</span>
            <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse-slow" title="System Online" />
          </div>
        </div>
      </footer>
    </div>
  );
}
