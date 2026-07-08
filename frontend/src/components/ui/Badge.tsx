import React from 'react'

export const Badge: React.FC<{ children: React.ReactNode, variant?: 'success'|'warning'|'danger'|'default' }> = ({ children, variant = 'default' }) => {
  const variants = {
    success: 'bg-success/10 text-success border border-success/20',
    warning: 'bg-warning/10 text-warning border border-warning/20',
    danger: 'bg-destructive/10 text-destructive border border-destructive/20',
    default: 'bg-secondary text-secondary-foreground border border-border'
  }
  return <span className={`px-2 py-1 rounded-full text-xs font-semibold ${variants[variant]}`}>{children}</span>
}
