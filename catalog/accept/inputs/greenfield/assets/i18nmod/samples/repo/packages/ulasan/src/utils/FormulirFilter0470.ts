// ulasan/utils/FormulirFilter0470.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFilter0470(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.banner.cta"));
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(t('ulasan.banner.title'));
  lines.push(tp('ulasan.count.items', items.length));
  lines.push(t('ulasan.form.title'));
  lines.push(t('ulasan.detail.action', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'ulasan.count.reviews',
      items.length,
    ),
  );
  return lines;
}

