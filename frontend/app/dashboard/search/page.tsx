'use client';

import { useEffect, useState, useCallback, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import { Search, User, Calendar, Building2, BookOpen, Beaker, ChevronRight } from 'lucide-react';
import type { SearchResult, SearchEntityResult, TimetableEntry, DayOfWeek } from '@/types';

const DAYS: DayOfWeek[] = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
const DAY_LABELS: Record<DayOfWeek, string> = { monday: 'MON', tuesday: 'TUE', wednesday: 'WED', thursday: 'THU', friday: 'FRI', saturday: 'SAT' };
const DAY_COLORS: Record<DayOfWeek, string> = { monday: '#6366f1', tuesday: '#06b6d4', wednesday: '#10b981', thursday: '#f59e0b', friday: '#f43f5e', saturday: '#8b5cf6' };

const ENTITY_ICONS: Record<string, React.ElementType> = {
  faculty: User, section: Calendar, room: Building2, lab: Beaker, subject: BookOpen, department: Building2,
};

function WeeklyTimetable({ timetable, daySlots }: { timetable: Record<string, TimetableEntry[]>; daySlots?: string[] }) {
  const days = daySlots as DayOfWeek[] || DAYS;
  return (
    <div className="overflow-x-auto">
      <table style={{ width: '100%', borderCollapse: 'separate', borderSpacing: 0 }}>
        <thead>
          <tr>
            <th style={{ width: 60, padding: '8px 12px', fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600 }}>TIME</th>
            {days.map((day) => (
              <th key={day} style={{ padding: '8px', fontSize: '0.7rem', fontWeight: 700, color: DAY_COLORS[day], textAlign: 'center', minWidth: 120 }}>
                {DAY_LABELS[day]}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {/* Collect all unique time slots */}
          {Array.from(new Set(
            Object.values(timetable).flatMap((entries) => entries.map((e) => `${e.slot_number || 0}::${e.slot_label}::${e.start_time}::${e.end_time}`))
          )).sort((a, b) => Number(a.split('::')[0]) - Number(b.split('::')[0])).map((slotStr) => {
            const [, label, start] = slotStr.split('::');
            return (
              <tr key={slotStr}>
                <td style={{ padding: '4px 8px', fontSize: '0.65rem', color: 'var(--text-muted)', verticalAlign: 'middle', whiteSpace: 'nowrap' }}>
                  <div className="font-semibold">{label}</div>
                  <div style={{ fontSize: '0.6rem' }}>{start}</div>
                </td>
                {days.map((day) => {
                  const entry = timetable[day]?.find((e) => e.slot_label === label);
                  return (
                    <td key={day} style={{ padding: 4, verticalAlign: 'top' }}>
                      {entry ? (
                        <div
                          className={`timetable-slot ${entry.is_lab_session ? 'slot-laboratory' : 'slot-theory'}`}
                          style={{ fontSize: '0.72rem' }}
                        >
                          <div className="font-semibold truncate">{entry.subject_code}</div>
                          <div className="opacity-70 truncate">{entry.faculty_name?.split(' ').pop()}</div>
                          <div className="opacity-60 truncate">{entry.room_name}</div>
                        </div>
                      ) : (
                        <div style={{ minHeight: 60, background: 'var(--bg-glass)', borderRadius: 6, opacity: 0.3 }} />
                      )}
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function EntityResultCard({ result }: { result: SearchEntityResult }) {
  const [expanded, setExpanded] = useState(true);
  const Icon = ENTITY_ICONS[result.entity_type] || Search;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card overflow-hidden"
    >
      {/* Card Header */}
      <div
        className="flex items-center gap-3 p-4 cursor-pointer"
        onClick={() => setExpanded(!expanded)}
        style={{ borderBottom: expanded ? '1px solid var(--border-color)' : 'none' }}
      >
        <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
          <Icon className="w-5 h-5 text-white" />
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <h3 className="font-semibold" style={{ fontFamily: 'var(--font-display)' }}>{result.entity_name}</h3>
            {result.entity_code && <span className="badge badge-primary">{result.entity_code}</span>}
          </div>
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
            {result.entity_type.charAt(0).toUpperCase() + result.entity_type.slice(1)}
            {result.capacity ? ` • Capacity: ${result.capacity}` : ''}
          </p>
        </div>
        <ChevronRight className="w-4 h-4 transition-transform" style={{ color: 'var(--text-muted)', transform: expanded ? 'rotate(90deg)' : 'none' }} />
      </div>

      {/* Timetable or Classes */}
      {expanded && (
        <div className="p-4">
          {result.timetable ? (
            <WeeklyTimetable timetable={result.timetable} />
          ) : result.classes ? (
            <div className="space-y-2">
              <p className="text-xs font-semibold mb-3" style={{ color: 'var(--text-muted)' }}>SCHEDULED CLASSES</p>
              {result.classes.map((cls, i) => (
                <div key={i} className="flex items-center gap-3 p-3 rounded-xl" style={{ background: 'var(--bg-glass)' }}>
                  <div className="w-8 h-8 rounded-lg flex items-center justify-center text-xs font-bold text-white" style={{ background: DAY_COLORS[cls.day as DayOfWeek] || '#6366f1' }}>
                    {DAY_LABELS[cls.day as DayOfWeek]?.slice(0, 2)}
                  </div>
                  <div className="flex-1">
                    <div className="text-sm font-medium">{cls.section} • {cls.faculty}</div>
                    <div className="text-xs" style={{ color: 'var(--text-muted)' }}>{cls.room} • {cls.time}</div>
                  </div>
                  <span className="text-xs" style={{ color: 'var(--text-muted)' }}>{cls.start_time}</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-center py-4" style={{ color: 'var(--text-muted)' }}>No schedule data</p>
          )}
        </div>
      )}
    </motion.div>
  );
}

function SearchContent() {
  const searchParams = useSearchParams();
  const initialQuery = searchParams.get('q') || '';
  const [query, setQuery] = useState(initialQuery);
  const [results, setResults] = useState<SearchResult | null>(null);
  const [loading, setLoading] = useState(() => Boolean(initialQuery));
  const [typed, setTyped] = useState(initialQuery);

  const doSearch = useCallback(async (q: string) => {
    if (!q.trim()) { setResults(null); return; }
    setLoading(true);
    try {
      const data = await api.search(q) as SearchResult;
      setResults(data);
    } catch { /* ignore */ } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!initialQuery) return;
    let active = true;
    api.search(initialQuery)
      .then((data) => {
        if (active) setResults(data as SearchResult);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [initialQuery]);

  useEffect(() => {
    const timer = setTimeout(() => { if (typed !== query) { setQuery(typed); doSearch(typed); } }, 400);
    return () => clearTimeout(timer);
  }, [typed, query, doSearch]);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Search header */}
      <div>
        <h1 className="text-2xl font-bold mb-1 flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
          <Search className="w-6 h-6" style={{ color: 'var(--color-primary-light)' }} />
          Smart Search
        </h1>
        <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
          Search by faculty name, section, room, lab, or subject — auto-detected.
        </p>
      </div>

      {/* Search input */}
      <div className="search-bar flex items-center px-5 py-3 gap-3">
        <Search className="w-5 h-5 flex-shrink-0" style={{ color: 'var(--text-muted)' }} />
        <input
          id="search-page-input"
          type="text"
          value={typed}
          onChange={(e) => setTyped(e.target.value)}
          placeholder="Try: Ganesh   •   MCA AI DS A   •   Room 302   •   AI Lab   •   Machine Learning"
          className="flex-1 bg-transparent outline-none text-base"
          style={{ color: 'var(--text-primary)' }}
          autoFocus
        />
        {loading && <span className="spinner" style={{ width: 18, height: 18 }} />}
      </div>

      {/* Entity type tags */}
      <div className="flex flex-wrap gap-2">
        {['Faculty: Ganesh', 'Section: MCA AI DS A', 'Room: Room 302', 'Lab: AI Lab', 'Subject: Machine Learning'].map((example) => (
          <button
            key={example}
            onClick={() => { const q = example.split(': ')[1]; setTyped(q); setQuery(q); doSearch(q); }}
            className="text-xs px-3 py-1.5 rounded-full transition-all"
            style={{ background: 'var(--bg-glass)', border: '1px solid var(--border-color)', color: 'var(--text-secondary)' }}
          >
            {example}
          </button>
        ))}
      </div>

      {/* Results */}
      {results && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <span className="badge badge-primary">{results.entity_type}</span>
              <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
                {results.total} result{results.total !== 1 ? 's' : ''} for <strong style={{ color: 'var(--text-primary)' }}>&ldquo;{results.query}&rdquo;</strong>
              </p>
            </div>
          </div>

          {results.results.length === 0 ? (
            <div className="glass-card p-12 text-center">
              <Search className="w-10 h-10 mx-auto mb-3" style={{ color: 'var(--text-muted)' }} />
              <p style={{ color: 'var(--text-muted)' }}>{results.message || 'No results found. Try a different query.'}</p>
            </div>
          ) : (
            results.results.map((result) => (
              <EntityResultCard key={result.entity_id} result={result} />
            ))
          )}
        </div>
      )}

      {!results && !loading && (
        <div className="glass-card p-16 text-center">
          <div className="w-16 h-16 mx-auto mb-4 rounded-2xl flex items-center justify-center" style={{ background: 'linear-gradient(135deg, rgba(99,102,241,0.2), rgba(6,182,212,0.2))' }}>
            <Search className="w-8 h-8" style={{ color: 'var(--color-primary-light)' }} />
          </div>
          <h3 className="text-lg font-semibold mb-2">Start Searching</h3>
          <p className="text-sm" style={{ color: 'var(--text-muted)' }}>
            The system auto-detects faculty, sections, rooms, labs, and subjects.
          </p>
        </div>
      )}
    </div>
  );
}

export default function SearchPage() {
  return (
    <Suspense fallback={<div className="glass-card p-12 text-center"><span className="spinner mx-auto" /></div>}>
      <SearchContent />
    </Suspense>
  );
}
