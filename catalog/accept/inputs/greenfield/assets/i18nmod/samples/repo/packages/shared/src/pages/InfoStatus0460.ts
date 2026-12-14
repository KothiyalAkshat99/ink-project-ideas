// shared/pages/InfoStatus0460.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoStatus0460(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'shared.count.reviews',
      items.length,
    ),
  );
  lines.push(t('shared.list.note', { amount: fmtRp(total) }));
  lines.push(t("shared.detail.subtitle"));
  return lines;
}

