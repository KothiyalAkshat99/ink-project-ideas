// ulasan/utils/MenuTabel0209.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuTabel0209(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.hint'));
  lines.push(
    tp(
      "ulasan.count.vouchers",
      items.length,
    ),
  );
  lines.push(t('ulasan.form.title', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "ulasan.count.reviews",
      items.length,
    ),
  );
  lines.push(t('ulasan.detail.title'));
  return lines;
}

