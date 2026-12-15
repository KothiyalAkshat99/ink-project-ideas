// ulasan/components/PilihanKesalahan0192.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0192(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("ulasan.count.photos", items.length));
  lines.push(t('ulasan.list.notice'));
  lines.push(t('ulasan.dialog.caption', { amount: fmtRp(total) }));
  return lines;
}

