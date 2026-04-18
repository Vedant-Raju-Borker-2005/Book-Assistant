import { useState } from 'react';
import { triggerScrape } from '../api/client';

/**
 * Navbar — Fixed top navigation bar with brand, nav links, and scrape action.
 */
export default function Navbar({ activeTab, onTabChange }) {
  const [scraping, setScraping] = useState(false);
  const [scrapeMessage, setScrapeMessage] = useState('');

  const handleScrape = async () => {
    setScraping(true);
    setScrapeMessage('');
    try {
      const result = await triggerScrape(2);
      setScrapeMessage(result.message || 'Scraping complete!');
      // Auto-clear message after 5s
      setTimeout(() => setScrapeMessage(''), 5000);
    } catch (err) {
      setScrapeMessage(`Error: ${err.message}`);
    } finally {
      setScraping(false);
    }
  };

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-surface-dark/80 backdrop-blur-xl border-b border-surface-border">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Brand */}
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-orange to-brand-orange-dark flex items-center justify-center shadow-glow">
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
              </svg>
            </div>
            <div>
              <h1 className="text-lg font-bold text-text-primary tracking-tight">
                Book <span className="text-brand-orange">Intelligence</span>
              </h1>
              <p className="text-[10px] text-text-muted -mt-0.5 tracking-widest uppercase">Document Platform</p>
            </div>
          </div>

          {/* Nav Tabs */}
          <div className="flex items-center gap-1 bg-surface-card rounded-xl p-1">
            {['books', 'ask'].map((tab) => (
              <button
                key={tab}
                id={`nav-tab-${tab}`}
                onClick={() => onTabChange(tab)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                  activeTab === tab
                    ? 'bg-brand-orange text-white shadow-glow'
                    : 'text-text-secondary hover:text-text-primary hover:bg-surface-card-hover'
                }`}
              >
                {tab === 'books' ? '📚 Library' : '🤖 Ask AI'}
              </button>
            ))}
          </div>

          {/* Actions */}
          <div className="flex items-center gap-3">
            {scrapeMessage && (
              <span className="text-xs text-brand-orange animate-fade-in max-w-[200px] truncate">
                {scrapeMessage}
              </span>
            )}
            <button
              id="scrape-button"
              onClick={handleScrape}
              disabled={scraping}
              className="btn-primary text-sm flex items-center gap-2"
            >
              {scraping ? (
                <>
                  <svg className="animate-spin h-4 w-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                  </svg>
                  Scraping...
                </>
              ) : (
                <>
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                  </svg>
                  Scrape Books
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}
