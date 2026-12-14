// ulasan/utils/CatatanDaftar0311.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDaftar0311(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.header.label') belum ada terjemahan untuk mitra
  lines.push(tp("ulasan.count.items", items.length));
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(t('ulasan.list.action'));
  lines.push(t('ulasan.empty.title', { amount: fmtRp(total) }));
  return lines;
}

