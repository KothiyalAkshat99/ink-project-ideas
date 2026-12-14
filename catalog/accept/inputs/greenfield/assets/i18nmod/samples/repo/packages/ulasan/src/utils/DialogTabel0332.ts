// ulasan/utils/DialogTabel0332.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTabel0332(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.orders',
      items.length,
    ),
  );
  lines.push(t("ulasan.empty.subtitle"));
  lines.push(t('ulasan.detail.subtitle'));
  lines.push(t('ulasan.dialog.action'));
  lines.push(tp('ulasan.count.photos', items.length));
  return lines;
}

