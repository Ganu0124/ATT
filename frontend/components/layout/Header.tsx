'use client';

import { useState, useEffect, useRef, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { useThemeStore } from '@/store/theme';
import { useAuthStore } from '@/store/auth';
import { api } from '@/lib/api';
import { Bell, Moon, Sun, Search, X } from 'lucide-react';
import type { Notification, SearchResult } from '@/types';

export default function Header() {
  const { theme, toggleTheme } = useThemeStore();
  const user = useAuthStore((s) => s.user);
  const router = useRouter();
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<SearchResult | null>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [showResults, setShowResults] = useState(false);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [showNotifications, setShowNotifications] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  const searchRef = useRef<HTMLDivElement>(null);
  const searchTimer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);

  const loadNotifications = useCallback(async () => {
    try {
      const data = await api.getNotifications() as Notification[];
      setNotifications(data);
      setUnreadCount(data.filter((n) => !n.is_read).length);
    } catch { /* ignore */ }
  }, []);

  useEffect(() => {
    let active = true;
    api.getNotifications().then((data) => {
      if (active) {
        const notes = data as Notification[];
        setNotifications(notes);
        setUnreadCount(notes.filter((n) => !n.is_read).length);
      }
    }).catch(() => {});
    return () => { active = false; };
  }, []);

  const handleSearch = (value: string) => {
    setSearchQuery(value);
    if (searchTimer.current) clearTimeout(searchTimer.current);
    if (!value.trim()) {
      setSearchResults(null);
      setShowResults(false);
      return;
    }
    searchTimer.current = setTimeout(async () => {
      setIsSearching(true);
      try {
        const results = await api.search(value) as SearchResult;
        setSearchResults(results);
        setShowResults(true);
      } catch { /* ignore */ } finally {
        setIsSearching(false);
      }
    }, 400);
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/dashboard/search?q=${encodeURIComponent(searchQuery)}`);
      setShowResults(false);
    }
  };

  return (
    <header className="sticky top-0 z-30 h-16 flex items-center px-6 gap-4" style={{ background: 'rgba(var(--bg-secondary-rgb, 20, 20, 37), 0.8)', backdropFilter: 'blur(20px)', borderBottom: '1px solid var(--border-color)' }}>
      {/* Smart Search */}
      <div ref={searchRef} className="flex-1 max-w-xl relative">
        <form onSubmit={handleSearchSubmit}>
          <div className="search-bar flex items-center px-4 py-2 gap-3">
            <Search className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--text-muted)' }} />
            <input
              id="global-search"
              type="text"
              value={searchQuery}
              onChange={(e) => handleSearch(e.target.value)}
              placeholder="Search faculty, section, room, subject..."
              className="flex-1 bg-transparent outline-none text-sm"
              style={{ color: 'var(--text-primary)' }}
              onFocus={() => searchResults && setShowResults(true)}
            />
            {searchQuery && (
              <button type="button" onClick={() => { setSearchQuery(''); setShowResults(false); }}>
                <X className="w-3 h-3" style={{ color: 'var(--text-muted)' }} />
              </button>
            )}
            {isSearching && <span className="spinner" style={{ width: 14, height: 14 }} />}
          </div>
        </form>

        {/* Search dropdown */}
        {showResults && searchResults && (
          <div className="absolute top-full mt-2 left-0 right-0 glass-card z-50 max-h-80 overflow-y-auto" style={{ border: '1px solid var(--border-color)' }}>
            {searchResults.results.length === 0 ? (
              <div className="p-4 text-sm text-center" style={{ color: 'var(--text-muted)' }}>No results found</div>
            ) : (
              searchResults.results.map((result) => (
                <button
                  key={result.entity_id}
                  onClick={() => {
                    router.push(`/dashboard/search?q=${encodeURIComponent(searchQuery)}`);
                    setShowResults(false);
                  }}
                  className="w-full flex items-center gap-3 p-3 hover:bg-opacity-50 transition-colors text-left"
                  style={{ borderBottom: '1px solid var(--border-color)' }}
                >
                  <span className="badge badge-primary">{result.entity_type}</span>
                  <span className="font-medium text-sm" style={{ color: 'var(--text-primary)' }}>{result.entity_name}</span>
                </button>
              ))
            )}
            <button
              onClick={() => { router.push(`/dashboard/search?q=${encodeURIComponent(searchQuery)}`); setShowResults(false); }}
              className="w-full p-3 text-sm text-center font-medium"
              style={{ color: 'var(--color-primary-light)' }}
            >
              View all results →
            </button>
          </div>
        )}
      </div>

      <div className="flex items-center gap-2 ml-auto">
        {/* Theme toggle */}
        <button
          id="theme-toggle"
          onClick={toggleTheme}
          className="w-10 h-10 rounded-xl flex items-center justify-center transition-all"
          style={{ background: 'var(--bg-glass)', border: '1px solid var(--border-color)' }}
          title="Toggle theme"
        >
          {theme === 'dark' ? <Sun className="w-4 h-4" style={{ color: '#fbbf24' }} /> : <Moon className="w-4 h-4" style={{ color: '#818cf8' }} />}
        </button>

        {/* Notifications */}
        <div className="relative">
          <button
            id="notifications-btn"
            onClick={() => setShowNotifications(!showNotifications)}
            className="w-10 h-10 rounded-xl flex items-center justify-center transition-all relative"
            style={{ background: 'var(--bg-glass)', border: '1px solid var(--border-color)' }}
          >
            <Bell className="w-4 h-4" style={{ color: 'var(--text-secondary)' }} />
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 w-5 h-5 rounded-full text-xs flex items-center justify-center text-white font-bold" style={{ background: 'var(--color-danger)' }}>
                {unreadCount > 9 ? '9+' : unreadCount}
              </span>
            )}
          </button>

          {showNotifications && (
            <div className="absolute right-0 top-full mt-2 w-80 glass-card z-50 max-h-96 overflow-y-auto">
              <div className="p-4 border-b flex items-center justify-between" style={{ borderColor: 'var(--border-color)' }}>
                <span className="font-semibold text-sm">Notifications</span>
                {unreadCount > 0 && (
                  <button onClick={async () => { await api.markAllNotificationsRead(); loadNotifications(); }} className="text-xs" style={{ color: 'var(--color-primary-light)' }}>
                    Mark all read
                  </button>
                )}
              </div>
              {notifications.length === 0 ? (
                <div className="p-6 text-center text-sm" style={{ color: 'var(--text-muted)' }}>No notifications</div>
              ) : (
                notifications.slice(0, 10).map((n) => (
                  <div key={n.id} className={`p-4 border-b transition-colors ${!n.is_read ? 'bg-opacity-5' : ''}`} style={{ borderColor: 'var(--border-color)', background: !n.is_read ? 'rgba(99,102,241,0.05)' : 'transparent' }}>
                    <div className="flex items-start gap-2">
                      <span className={`badge badge-${n.type} mt-0.5`}>{n.type}</span>
                      <div className="flex-1">
                        <p className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>{n.title}</p>
                        <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>{n.message}</p>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          )}
        </div>

        {/* User avatar */}
        {user && (
          <div className="w-10 h-10 rounded-xl flex items-center justify-center text-sm font-bold text-white" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
            {(user.name || user.email || 'U').charAt(0).toUpperCase()}
          </div>
        )}
      </div>
    </header>
  );
}
