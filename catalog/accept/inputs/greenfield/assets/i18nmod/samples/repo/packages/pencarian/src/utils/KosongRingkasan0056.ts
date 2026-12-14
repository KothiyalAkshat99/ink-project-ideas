// pencarian/utils/KosongRingkasan0056.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongRingkasan0056(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.caption'));
  lines.push(t('pencarian.form.caption'));
  lines.push(t('pencarian.empty.cta'));
  lines.push(t('pencarian.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t("pencarian.banner.action"));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  return lines;
}

