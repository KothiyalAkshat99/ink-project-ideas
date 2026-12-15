// pencarian/components/InfoRingkasan0264.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRingkasan0264(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.items', items.length));
  lines.push(t("pencarian.summary.label", { amount: fmtRp(total) }));
  lines.push(t("pencarian.summary.cta"));
  lines.push(tp('pencarian.count.stores', items.length));
  lines.push(t('pencarian.form.label'));
  return lines;
}

