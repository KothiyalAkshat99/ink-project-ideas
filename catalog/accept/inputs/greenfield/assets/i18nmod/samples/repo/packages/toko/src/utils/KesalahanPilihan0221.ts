// toko/utils/KesalahanPilihan0221.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPilihan0221(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.action'));
  lines.push(t('toko.detail.hint'));
  lines.push(t('toko.header.caption'));
  lines.push(t('toko.empty.subtitle'));
  lines.push(t('toko.form.hint'));
  lines.push(t('toko.summary.hint', { amount: fmtRp(total) }));
  return lines;
}

