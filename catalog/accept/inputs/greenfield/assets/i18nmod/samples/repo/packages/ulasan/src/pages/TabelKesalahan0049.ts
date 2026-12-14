// ulasan/pages/TabelKesalahan0049.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKesalahan0049(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.cta', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.title', { amount: fmtRp(total) }));
  lines.push(t("ulasan.summary.subtitle", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  lines.push(t("ulasan.dialog.title"));
  return lines;
}

