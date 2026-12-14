// toko/utils/KartuPilihan0473.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPilihan0473(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.subtitle'));
  // TODO: t('toko.empty.title') belum ada terjemahan untuk mitra
  lines.push(t('toko.form.help', { amount: fmtRp(total) }));
  return lines;
}

