import { useEffect, useRef } from 'react';

interface AlertDialogProps {
  open: boolean;
  title: string;
  description: string;
  confirmLabel?: string;
  busy?: boolean;
  onConfirm: () => void;
  onClose: () => void;
}

export function AlertDialog({ open, title, description, confirmLabel = 'Confirmer', busy = false, onConfirm, onClose }: AlertDialogProps) {
  const cancelRef = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (!open) return;
    const previous = document.activeElement as HTMLElement | null;
    cancelRef.current?.focus();
    const onKeyDown = (event: KeyboardEvent) => { if (event.key === 'Escape' && !busy) onClose(); };
    document.addEventListener('keydown', onKeyDown);
    return () => { document.removeEventListener('keydown', onKeyDown); previous?.focus(); };
  }, [open, busy, onClose]);
  if (!open) return null;
  return <div className="dialog-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget && !busy) onClose(); }}><div className="dialog" role="alertdialog" aria-modal="true" aria-labelledby="dialog-title" aria-describedby="dialog-description"><h2 id="dialog-title">{title}</h2><p id="dialog-description" className="muted">{description}</p><div className="dialog-actions"><button ref={cancelRef} type="button" className="btn btn-secondary" onClick={onClose} disabled={busy}>Annuler</button><button type="button" className="btn btn-danger" onClick={onConfirm} disabled={busy}>{busy ? 'Suppression…' : confirmLabel}</button></div></div></div>;
}
