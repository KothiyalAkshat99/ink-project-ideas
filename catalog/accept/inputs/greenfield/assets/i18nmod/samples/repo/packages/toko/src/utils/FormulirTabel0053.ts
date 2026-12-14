// toko/utils/FormulirTabel0053.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTabel0053(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.caption'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.detail.title', { amount: fmtRp(total) }));
  lines.push(t('toko.list.hint'));
  lines.push(t('toko.banner.help'));
  return lines;
}

