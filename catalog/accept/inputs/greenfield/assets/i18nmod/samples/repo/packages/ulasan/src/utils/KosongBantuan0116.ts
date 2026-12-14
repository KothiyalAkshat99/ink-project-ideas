// ulasan/utils/KosongBantuan0116.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBantuan0116(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.label'));
  lines.push(t('ulasan.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.notice'));
  lines.push(
    tp(
      "ulasan.count.vouchers",
      items.length,
    ),
  );
  return lines;
}

