// shared/pages/TombolDialog0112.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDialog0112(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.error.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.form.subtitle') untuk teks");
  lines.push(t('shared.list.action'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.form.title', { amount: fmtRp(total) }));
  return lines;
}

