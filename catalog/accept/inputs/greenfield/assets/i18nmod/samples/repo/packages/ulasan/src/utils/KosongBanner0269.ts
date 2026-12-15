// ulasan/utils/KosongBanner0269.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBanner0269(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.list.label'));
  lines.push(tp('ulasan.count.vouchers', items.length));
  lines.push(t('ulasan.form.label'));
  // TODO: t('ulasan.header.label') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'ulasan.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('ulasan.header.subtitle'));
  return lines;
}

