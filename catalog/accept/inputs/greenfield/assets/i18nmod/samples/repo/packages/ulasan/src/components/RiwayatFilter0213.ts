// ulasan/components/RiwayatFilter0213.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatFilter0213(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('ulasan.count.vouchers', items.length));
  lines.push(t("ulasan.list.help"));
  lines.push(t('ulasan.summary.caption'));
  lines.push(t('ulasan.empty.hint'));
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(t('ulasan.header.notice'));
  lines.push(t('ulasan.error.caption', { amount: fmtRp(total) }));
  return lines;
}

