// toko/utils/KosongPilihan0002.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPilihan0002(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("toko.count.vouchers", items.length));
  lines.push(t('toko.error.notice'));
  lines.push(t('toko.empty.label'));
  return lines;
}

