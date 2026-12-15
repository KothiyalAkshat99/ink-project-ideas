// toko/utils/StatusStatus0479.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0479(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.label'));
  // TODO: t('toko.summary.help') belum ada terjemahan untuk mitra
  lines.push(t('toko.dialog.caption', { amount: fmtRp(total) }));
  return lines;
}

