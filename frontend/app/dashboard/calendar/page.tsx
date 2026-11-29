'use client';

import { useState } from 'react';
import {
  CalendarDays, Plus, Clock, MapPin, Tag,
  ChevronLeft, ChevronRight, CheckCircle2
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, Badge, Modal } from '@/components/ui';
import toast from 'react-hot-toast';

interface CalendarEvent {
  id: string;
  title: string;
  event_type: 'semester' | 'holiday' | 'exam' | 'event' | 'working_saturday';
  start_date: string;
  end_date: string;
  description?: string;
}

const INITIAL_EVENTS: CalendarEvent[] = [
  { id: '1', title: 'Autumn Semester 2026-27 Commencement', event_type: 'semester', start_date: '2026-08-01', end_date: '2026-12-15', description: 'Academic term start' },
  { id: '2', title: 'Independence Day', event_type: 'holiday', start_date: '2026-08-15', end_date: '2026-08-15', description: 'National Holiday' },
  { id: '3', title: 'Ganesh Chaturthi', event_type: 'holiday', start_date: '2026-09-07', end_date: '2026-09-07', description: 'Institutional Holiday' },
  { id: '4', title: 'Mid-Term Examinations', event_type: 'exam', start_date: '2026-10-10', end_date: '2026-10-18', description: 'Continuous Assessment Tests' },
  { id: '5', title: 'Ayudha Puja & Vijayadashami', event_type: 'holiday', start_date: '2026-10-23', end_date: '2026-10-24', description: 'Festival Holiday' },
  { id: '6', title: 'Special Working Saturday (Monday Time Table)', event_type: 'working_saturday', start_date: '2026-11-07', end_date: '2026-11-07', description: 'Compensatory working day' },
  { id: '7', title: 'End-Semester Theory & Practical Exams', event_type: 'exam', start_date: '2026-12-01', end_date: '2026-12-18', description: 'Final University Examinations' },
];

export default function AcademicCalendarPage() {
  const [events, setEvents] = useState<CalendarEvent[]>(INITIAL_EVENTS);
  const [modalOpen, setModalOpen] = useState(false);
  const [newEvent, setNewEvent] = useState({
    title: '',
    event_type: 'holiday' as CalendarEvent['event_type'],
    start_date: '',
    end_date: '',
    description: '',
  });

  const handleAddEvent = () => {
    if (!newEvent.title || !newEvent.start_date) {
      toast.error('Title and start date are required');
      return;
    }
    const created: CalendarEvent = {
      id: crypto.randomUUID(),
      title: newEvent.title,
      event_type: newEvent.event_type,
      start_date: newEvent.start_date,
      end_date: newEvent.end_date || newEvent.start_date,
      description: newEvent.description,
    };
    setEvents([...events, created]);
    setModalOpen(false);
    toast.success('Calendar event added successfully');
  };

  const getBadgeVariant = (type: CalendarEvent['event_type']) => {
    switch (type) {
      case 'semester': return 'primary';
      case 'holiday': return 'danger';
      case 'exam': return 'warning';
      case 'working_saturday': return 'secondary';
      default: return 'info';
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(6, 182, 212, 0.15), rgba(99, 102, 241, 0.1))', borderColor: 'rgba(6, 182, 212, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-cyan-600 shadow-lg shadow-cyan-500/30">
            <CalendarDays className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Institutional Academic Calendar</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">
                Academic Year 2026-27
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Working days, institutional holidays, exam periods, and timetable schedule constraints.
            </p>
          </div>
        </div>

        <button
          onClick={() => setModalOpen(true)}
          className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-cyan-600 hover:bg-cyan-500 text-white shadow-lg shadow-cyan-600/30 transition-all self-start sm:self-auto"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Add Academic Event</span>
        </button>
      </div>

      {/* Events Table */}
      <Card>
        <CardHeader>
          <CardTitle>Schedule of Academic Events</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b text-slate-400" style={{ borderColor: 'var(--border-color)' }}>
                  <th className="pb-3 font-semibold">Event Name</th>
                  <th className="pb-3 font-semibold">Category</th>
                  <th className="pb-3 font-semibold">Start Date</th>
                  <th className="pb-3 font-semibold">End Date</th>
                  <th className="pb-3 font-semibold">Description</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {events.map((e) => (
                  <tr key={e.id} className="hover:bg-white/5 transition-colors">
                    <td className="py-3 font-bold text-white">{e.title}</td>
                    <td className="py-3">
                      <Badge variant={getBadgeVariant(e.event_type)}>
                        {e.event_type.replace('_', ' ')}
                      </Badge>
                    </td>
                    <td className="py-3 text-slate-300">{e.start_date}</td>
                    <td className="py-3 text-slate-300">{e.end_date}</td>
                    <td className="py-3 text-slate-400">{e.description || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Add Event Modal */}
      {modalOpen && (
        <Modal
          isOpen={modalOpen}
          onClose={() => setModalOpen(false)}
          title="Add Calendar Event"
          description="Schedule a new holiday, working Saturday, or exam period."
        >
          <div className="space-y-4 text-xs">
            <div>
              <label className="block text-slate-400 font-semibold mb-1">Event Title</label>
              <input
                value={newEvent.title}
                onChange={(e) => setNewEvent({ ...newEvent, title: e.target.value })}
                placeholder="e.g. Mid-Term Examination"
                className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
              />
            </div>

            <div>
              <label className="block text-slate-400 font-semibold mb-1">Category</label>
              <select
                value={newEvent.event_type}
                onChange={(e) => setNewEvent({ ...newEvent, event_type: e.target.value as CalendarEvent['event_type'] })}
                className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
              >
                <option value="holiday">Holiday</option>
                <option value="exam">Examination Period</option>
                <option value="working_saturday">Special Working Saturday</option>
                <option value="semester">Semester Milestone</option>
                <option value="event">Institutional Event</option>
              </select>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-slate-400 font-semibold mb-1">Start Date</label>
                <input
                  type="date"
                  value={newEvent.start_date}
                  onChange={(e) => setNewEvent({ ...newEvent, start_date: e.target.value })}
                  className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
                />
              </div>
              <div>
                <label className="block text-slate-400 font-semibold mb-1">End Date</label>
                <input
                  type="date"
                  value={newEvent.end_date}
                  onChange={(e) => setNewEvent({ ...newEvent, end_date: e.target.value })}
                  className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                className="btn btn-secondary px-3 py-1.5 text-xs"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleAddEvent}
                className="btn btn-primary px-3 py-1.5 text-xs bg-cyan-600 hover:bg-cyan-500 text-white"
              >
                Save Event
              </button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
