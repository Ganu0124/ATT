'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, Beaker, Edit2, Trash2 } from 'lucide-react';
import type { Room } from '@/types';

const ROOM_TYPES = [
  { value: 'classroom', label: 'Classroom' },
  { value: 'laboratory', label: 'Laboratory' },
  { value: 'seminar_hall', label: 'Seminar Hall' },
  { value: 'auditorium', label: 'Auditorium' },
];

const typeColors: Record<string, string> = {
  classroom: 'badge-primary',
  laboratory: 'badge-success',
  seminar_hall: 'badge-warning',
  auditorium: 'badge-info',
};

export default function RoomsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [filter, setFilter] = useState('');
  const [form, setForm] = useState({ name: '', code: '', capacity: 60, room_type: 'classroom', building: '', floor: 0, has_projector: false, has_ac: false, has_smart_board: false });

  const { data: rooms, isLoading } = useQuery<Room[]>({
    queryKey: ['rooms', filter],
    queryFn: () => api.getRooms(filter || undefined) as Promise<Room[]>,
  });

  const createMutation = useMutation({
    mutationFn: (data: object) => api.createRoom(data),
    onSuccess: () => { toast.success('Room created'); qc.invalidateQueries({ queryKey: ['rooms'] }); setShowForm(false); },
    onError: (e: Error) => toast.error(e.message),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteRoom(id),
    onSuccess: () => { toast.success('Room deleted'); qc.invalidateQueries({ queryKey: ['rooms'] }); },
    onError: (e: Error) => toast.error(e.message),
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Beaker className="w-6 h-6" style={{ color: 'var(--color-secondary)' }} />
            Rooms & Labs
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>{rooms?.length ?? 0} spaces available</p>
        </div>
        <div className="flex gap-3">
          <select value={filter} onChange={(e) => setFilter(e.target.value)} className="input text-sm" style={{ width: 150, cursor: 'pointer' }}>
            <option value="" style={{ background: 'var(--bg-card)' }}>All Types</option>
            {ROOM_TYPES.map((t) => <option key={t.value} value={t.value} style={{ background: 'var(--bg-card)' }}>{t.label}</option>)}
          </select>
          <button id="add-room-btn" onClick={() => setShowForm(true)} className="btn btn-primary"><Plus className="w-4 h-4" /> Add Room</button>
        </div>
      </div>

      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal-content p-8" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-6">Add Room / Lab</h2>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div><label className="label">Name</label><input id="room-name" className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Room 301" /></div>
                <div><label className="label">Code</label><input id="room-code" className="input" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })} placeholder="R301" /></div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div><label className="label">Capacity</label><input type="number" className="input" value={form.capacity} onChange={(e) => setForm({ ...form, capacity: Number(e.target.value) })} /></div>
                <div><label className="label">Type</label>
                  <select className="input" value={form.room_type} onChange={(e) => setForm({ ...form, room_type: e.target.value })} style={{ cursor: 'pointer' }}>
                    {ROOM_TYPES.map((t) => <option key={t.value} value={t.value} style={{ background: 'var(--bg-card)' }}>{t.label}</option>)}
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div><label className="label">Building</label><input className="input" value={form.building} onChange={(e) => setForm({ ...form, building: e.target.value })} placeholder="Block A" /></div>
                <div><label className="label">Floor</label><input type="number" className="input" value={form.floor} onChange={(e) => setForm({ ...form, floor: Number(e.target.value) })} /></div>
              </div>
              <div className="flex gap-6">
                {(['has_projector', 'has_ac', 'has_smart_board'] as const).map((key) => (
                  <label key={key} className="flex items-center gap-2 cursor-pointer text-sm" style={{ color: 'var(--text-secondary)' }}>
                    <input type="checkbox" checked={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.checked })} className="rounded" />
                    {key.replace('has_', '').replace('_', ' ').toUpperCase()}
                  </label>
                ))}
              </div>
              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary flex-1">Cancel</button>
                <button id="room-submit" onClick={() => createMutation.mutate(form)} className="btn btn-primary flex-1" disabled={createMutation.isPending}>
                  {createMutation.isPending ? 'Saving...' : 'Add Room'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Rooms Grid */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{[...Array(6)].map((_, i) => <div key={i} className="skeleton h-40" />)}</div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {rooms?.map((room, i) => (
            <motion.div key={room.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.04 }} className="glass-card p-5">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="font-semibold">{room.name}</h3>
                  <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>{room.building}{room.floor !== null && room.floor !== undefined ? ` • Floor ${room.floor}` : ''}</p>
                </div>
                <span className={`badge ${typeColors[room.room_type] || 'badge-primary'}`}>{room.room_type.replace('_', ' ')}</span>
              </div>
              <div className="text-2xl font-bold mb-3 gradient-text">{room.capacity}</div>
              <p className="text-xs mb-3" style={{ color: 'var(--text-muted)' }}>capacity</p>
              <div className="flex gap-2 flex-wrap">
                {room.has_projector && <span className="badge badge-info text-xs">Projector</span>}
                {room.has_ac && <span className="badge badge-success text-xs">AC</span>}
                {room.has_smart_board && <span className="badge badge-warning text-xs">Smart Board</span>}
              </div>
              <div className="flex justify-end mt-3">
                <button onClick={() => { if (confirm('Delete this room?')) deleteMutation.mutate(room.id); }} style={{ color: 'var(--color-danger)' }}>
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
