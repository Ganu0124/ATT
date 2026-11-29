import React from 'react';

export type BadgeVariant = 'primary' | 'secondary' | 'success' | 'warning' | 'danger' | 'info' | 'outline';

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  size?: 'sm' | 'md' | 'lg';
}

const variantStyles: Record<BadgeVariant, string> = {
  primary: 'bg-indigo-500/20 text-indigo-300 border-indigo-500/30',
  secondary: 'bg-cyan-500/20 text-cyan-300 border-cyan-500/30',
  success: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30',
  warning: 'bg-amber-500/20 text-amber-300 border-amber-500/30',
  danger: 'bg-rose-500/20 text-rose-300 border-rose-500/30',
  info: 'bg-blue-500/20 text-blue-300 border-blue-500/30',
  outline: 'bg-transparent text-slate-300 border-slate-600',
};

const sizeStyles = {
  sm: 'text-[10px] px-2 py-0.5',
  md: 'text-xs px-2.5 py-1',
  lg: 'text-sm px-3 py-1.5',
};

export function Badge({
  className = '',
  variant = 'primary',
  size = 'sm',
  children,
  ...props
}: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center gap-1 font-semibold border rounded-md uppercase tracking-wider ${variantStyles[variant]} ${sizeStyles[size]} ${className}`}
      {...props}
    >
      {children}
    </span>
  );
}

export function StatusBadge({ status }: { status: string }) {
  const s = status.toLowerCase();
  switch (s) {
    case 'published':
      return <Badge variant="success">Published</Badge>;
    case 'approved':
      return <Badge variant="success">Approved</Badge>;
    case 'submitted':
    case 'under_review':
      return <Badge variant="warning">Under Review</Badge>;
    case 'draft':
      return <Badge variant="secondary">Draft</Badge>;
    case 'rejected':
      return <Badge variant="danger">Rejected</Badge>;
    case 'archived':
      return <Badge variant="outline">Archived</Badge>;
    default:
      return <Badge variant="outline">{status}</Badge>;
  }
}

export function RoleBadge({ role }: { role: string }) {
  switch (role) {
    case 'super_admin':
      return <Badge variant="danger">Super Admin</Badge>;
    case 'admin':
      return <Badge variant="primary">Administrator</Badge>;
    case 'hod':
      return <Badge variant="secondary">HOD</Badge>;
    case 'faculty':
      return <Badge variant="info">Faculty</Badge>;
    case 'student':
      return <Badge variant="success">Student</Badge>;
    default:
      return <Badge variant="outline">{role}</Badge>;
  }
}
