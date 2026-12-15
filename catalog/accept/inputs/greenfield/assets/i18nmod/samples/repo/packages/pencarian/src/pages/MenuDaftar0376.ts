// pencarian/pages/MenuDaftar0376.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDaftar0376(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.summary.action', { amount: fmtRp(total) }));
  // TODO: t('pencarian.error.help') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.banner.hint', { amount: fmtRp(total) }));
  return lines;
}

