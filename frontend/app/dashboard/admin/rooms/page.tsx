'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, Beaker, Trash2, Search, Filter, ShieldCheck, Sparkles, Building2 } from 'lucide-react';
import type { Room } from '@/types';

const ROOM_TYPES = [
  { value: 'classroom', label: 'Classroom' },
  { value: 'laboratory', label: 'Laboratory' },
  { value: 'seminar_hall', label: 'Seminar Hall' },
  { value: 'auditorium', label: 'Auditorium' },
];

const TIERS = [
  { value: 'ALL', label: 'All Tiers' },
  { value: 'VERIFIED', label: 'Verified Ground Truth (56)' },
  { value: 'BENCHMARK', label: 'Benchmark Audit (77)' },
  { value: 'SYNTHETIC', label: 'Synthetic Scaled (87)' },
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
  const [typeFilter, setTypeFilter] = useState('');
  const [tierFilter, setTierFilter] = useState('ALL');
  const [searchQuery, setSearchQuery] = useState('');

  const [form, setForm] = useState({
    name: '',
    code: '',
    capacity: 60,
    room_type: 'classroom',
    building: 'Main Block',
    floor: 0,
    tier: 'VERIFIED' as 'VERIFIED' | 'BENCHMARK' | 'SYNTHETIC',
    has_projector: false,
    has_ac: false,
    has_smart_board: false,
  });

  const { data: rooms, isLoading } = useQuery<Room[]>({
    queryKey: ['rooms'],
    queryFn: () => api.getRooms() as Promise<Room[]>,
  });

  const createMutation = useMutation({
    mutationFn: (data: object) => api.createRoom(data),
    onSuccess: () => {
      toast.success('Room created successfully');
      qc.invalidateQueries({ queryKey: ['rooms'] });
      setShowForm(false);
    },
    onError: (e: Error) => toast.error(e.message),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteRoom(id),
    onSuccess: () => {
      toast.success('Room deleted');
      qc.invalidateQueries({ queryKey: ['rooms'] });
    },
    onError: (e: Error) => toast.error(e.message),
  });

  const filteredRooms = rooms?.filter((r) => {
    if (typeFilter && r.room_type !== typeFilter) return false;
    if (tierFilter !== 'ALL') {
      const roomTier = r.tier || 'VERIFIED';
      if (roomTier !== tierFilter) return false;
    }
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      const match =
        r.name?.toLowerCase().includes(q) ||
        r.code?.toLowerCase().includes(q) ||
        r.building?.toLowerCase().includes(q);
      if (!match) return false;
    }
    return true;
  });

  const verifiedCount = rooms?.filter((r) => !r.tier || r.tier === 'VERIFIED').length || 0;
  const labCount = rooms?.filter((r) => r.room_type === 'laboratory').length || 0;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Beaker className="w-6 h-6" style={{ color: 'var(--color-secondary)' }} />
            Campus Infrastructure & Room Inventory
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            {rooms?.length ?? 0} total spaces • Ground-truth verified campus resources for Amrita Mysuru
          </p>
        </div>
        <div className="flex gap-3">
          <button id="add-room-btn" onClick={() => setShowForm(true)} className="btn btn-primary gap-1.5 text-sm">
            <Plus className="w-4 h-4" /> Add Space
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="glass-card p-4 flex items-center gap-3">
          <Building2 className="w-8 h-8 text-indigo-400" />
          <div>
            <div className="text-xs text-slate-400">Total Campus Inventory</div>
            <div className="text-xl font-bold text-white">{rooms?.length || 0} Spaces</div>
          </div>
        </div>
        <div className="glass-card p-4 flex items-center gap-3">
          <ShieldCheck className="w-8 h-8 text-emerald-400" />
          <div>
            <div className="text-xs text-slate-400">Verified Ground Truth</div>
            <div className="text-xl font-bold text-emerald-400">{verifiedCount} Verified</div>
          </div>
        </div>
        <div className="glass-card p-4 flex items-center gap-3">
          <Beaker className="w-8 h-8 text-cyan-400" />
          <div>
            <div className="text-xs text-slate-400">Computer & Science Labs</div>
            <div className="text-xl font-bold text-cyan-400">{labCount} Laboratories</div>
          </div>
        </div>
      </div>

      {/* Filter Bar */}
      <div className="glass-card p-3 rounded-xl flex items-center gap-3 flex-wrap text-xs">
        <div className="flex items-center gap-2 flex-1 min-w-[200px]">
          <Search className="w-4 h-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search room name, code, or building..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="bg-transparent border-none text-xs text-white placeholder-slate-500 focus:outline-none w-full"
          />
        </div>

        <select
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="input text-xs py-1.5 px-2.5 w-36"
        >
          <option value="">All Types</option>
          {ROOM_TYPES.map((t) => (
            <option key={t.value} value={t.value}>{t.label}</option>
          ))}
        </select>

        <select
          value={tierFilter}
          onChange={(e) => setTierFilter(e.target.value)}
          className="input text-xs py-1.5 px-2.5 w-44"
        >
          {TIERS.map((t) => (
            <option key={t.value} value={t.value}>{t.label}</option>
          ))}
        </select>
      </div>

      {/* Add Room Modal */}
      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal-content p-8 max-w-lg w-full" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-6">Add Campus Room / Laboratory</h2>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Name</label>
                  <input id="room-name" className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Room 301 / Lab 1" />
                </div>
                <div>
                  <label className="label">Code</label>
                  <input id="room-code" className="input" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })} placeholder="R301 / LAB1" />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Capacity</label>
                  <input type="number" className="input" value={form.capacity} onChange={(e) => setForm({ ...form, capacity: Number(e.target.value) })} />
                </div>
                <div>
                  <label className="label">Type</label>
                  <select className="input" value={form.room_type} onChange={(e) => setForm({ ...form, room_type: e.target.value })} style={{ cursor: 'pointer' }}>
                    {ROOM_TYPES.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-3 gap-4">
                <div>
                  <label className="label">Building</label>
                  <input className="input" value={form.building} onChange={(e) => setForm({ ...form, building: e.target.value })} placeholder="Main Block" />
                </div>
                <div>
                  <label className="label">Floor</label>
                  <input type="number" className="input" value={form.floor} onChange={(e) => setForm({ ...form, floor: Number(e.target.value) })} />
                </div>
                <div>
                  <label className="label">Audit Tier</label>
                  <select
                    className="input text-xs"
                    value={form.tier}
                    onChange={(e) => setForm({ ...form, tier: e.target.value as any })}
                  >
                    <option value="VERIFIED">Verified Ground Truth</option>
                    <option value="BENCHMARK">Benchmark Space</option>
                    <option value="SYNTHETIC">Synthetic Extension</option>
                  </select>
                </div>
              </div>
              <div className="flex gap-6 pt-2">
                {(['has_projector', 'has_ac', 'has_smart_board'] as const).map((key) => (
                  <label key={key} className="flex items-center gap-2 cursor-pointer text-sm" style={{ color: 'var(--text-secondary)' }}>
                    <input type="checkbox" checked={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.checked })} className="rounded" />
                    {key.replace('has_', '').replace('_', ' ').toUpperCase()}
                  </label>
                ))}
              </div>
              <div className="flex gap-3 pt-4">
                <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary flex-1">Cancel</button>
                <button id="room-submit" onClick={() => createMutation.mutate(form)} className="btn btn-primary flex-1" disabled={createMutation.isPending}>
                  {createMutation.isPending ? 'Saving...' : 'Add Space'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Rooms Grid */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[...Array(6)].map((_, i) => <div key={i} className="skeleton h-44" />)}
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredRooms?.map((room, i) => {
            const tier = room.tier || 'VERIFIED';
            return (
              <motion.div key={room.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.03 }} className="glass-card p-5 flex flex-col justify-between">
                <div>
                  <div className="flex items-start justify-between mb-3">
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="font-semibold text-white">{room.name}</h3>
                        <span className={`text-[10px] font-mono px-2 py-0.5 rounded ${
                          tier === 'VERIFIED'
                            ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                            : tier === 'BENCHMARK'
                            ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                            : 'bg-indigo-500/20 text-indigo-400 border border-indigo-500/30'
                        }`}>
                          {tier}
                        </span>
                      </div>
                      <p className="text-xs mt-1 text-slate-400">
                        {room.building}{room.floor !== null && room.floor !== undefined ? ` • Floor ${room.floor}` : ''} ({room.code})
                      </p>
                    </div>
                    <span className={`badge ${typeColors[room.room_type] || 'badge-primary'}`}>
                      {room.room_type.replace('_', ' ')}
                    </span>
                  </div>

                  <div className="text-2xl font-bold mb-1 gradient-text">{room.capacity} Seats</div>
                  <p className="text-[11px] mb-3 text-slate-500">Seating Capacity</p>

                  <div className="flex gap-1.5 flex-wrap">
                    {room.room_type === 'laboratory' && (
                      <span className="badge badge-success text-[10px]">🧪 Practical Lab</span>
                    )}
                    {room.has_projector && <span className="badge badge-info text-[10px]">Projector</span>}
                    {room.has_ac && <span className="badge badge-success text-[10px]">Air Conditioned</span>}
                    {room.has_smart_board && <span className="badge badge-warning text-[10px]">Smart Board</span>}
                  </div>
                </div>

                <div className="flex justify-end mt-4 pt-3 border-t border-white/5">
                  <button
                    onClick={() => { if (confirm('Delete this room from campus inventory?')) deleteMutation.mutate(room.id); }}
                    className="text-rose-400 hover:text-rose-300 text-xs flex items-center gap-1"
                  >
                    <Trash2 className="w-3.5 h-3.5" /> Remove
                  </button>
                </div>
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
}
