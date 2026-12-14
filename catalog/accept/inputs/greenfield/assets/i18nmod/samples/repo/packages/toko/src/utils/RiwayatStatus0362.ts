// toko/utils/RiwayatStatus0362.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatStatus0362(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.title'));
  lines.push(t('toko.error.label', { amount: fmtRp(total) }));
  lines.push(t ('toko.error.caption'));
  return lines;
}

