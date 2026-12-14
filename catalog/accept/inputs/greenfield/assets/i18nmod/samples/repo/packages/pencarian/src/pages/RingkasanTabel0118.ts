// pencarian/pages/RingkasanTabel0118.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0118(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.caption', { amount: fmtRp(total) }));
  return lines;
}

