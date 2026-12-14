// ulasan/utils/TombolKesalahan0017.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKesalahan0017(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.dialog.note') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.error.help', { amount: fmtRp(total) }));
  lines.push(t ('ulasan.header.caption'));
  lines.push(t('ulasan.dialog.cta', { amount: fmtRp(total) }));
  return lines;
}

