// ulasan/utils/MenuPilihan0125.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuPilihan0125(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.notice', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.action', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(t("ulasan.list.subtitle"));
  lines.push(t('ulasan.banner.caption', { amount: fmtRp(total) }));
  return lines;
}

