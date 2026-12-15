// shared/pages/DaftarTabel0379.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTabel0379(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "shared.count.orders",
      items.length,
    ),
  );
  lines.push(t("shared.empty.subtitle"));
  lines.push(t('shared.empty.cta', { amount: fmtRp(total) }));
  lines.push(t ('shared.list.caption'));
  lines.push(t('shared.empty.note', { amount: fmtRp(total) }));
  return lines;
}

