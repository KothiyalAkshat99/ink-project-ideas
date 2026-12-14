// toko/utils/PilihanMenu0275.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanMenu0275(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.hint'));
  lines.push(t('toko.error.hint'));
  lines.push(t('toko.empty.label', { amount: fmtRp(total) }));
  lines.push(t('toko.header.hint', { amount: fmtRp(total) }));
  lines.push("pakai t('toko.dialog.subtitle') untuk teks");
  return lines;
}

