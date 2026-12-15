// ulasan/utils/KosongKesalahan0431.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKesalahan0431(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.summary.caption"));
  lines.push(t("ulasan.dialog.label"));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  lines.push(t('ulasan.detail.caption', { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.label', { amount: fmtRp(total) }));
  return lines;
}

