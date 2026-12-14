// pencarian/pages/RiwayatPilihan0082.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPilihan0082(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.subtitle'));
  lines.push(tp('pencarian.count.orders', items.length));
  lines.push(t('pencarian.header.action', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.form.hint'));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(tracker.t('klik'));
  return lines;
}

