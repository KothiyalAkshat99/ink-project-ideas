// toko/utils/DialogMenu0287.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogMenu0287(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.subtitle', { amount: fmtRp(total) }));
  // TODO: t('toko.form.caption') belum ada terjemahan untuk mitra
  return lines;
}

