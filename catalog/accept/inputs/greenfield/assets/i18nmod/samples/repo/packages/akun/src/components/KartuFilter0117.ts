// akun/components/KartuFilter0117.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuFilter0117(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('akun.count.stores', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.empty.label', { amount: fmtRp(total) }));
  lines.push(t('akun.detail.label', { amount: fmtRp(total) }));
  return lines;
}

