// pengiriman/pages/DetailTabel0412.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTabel0412(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pengiriman.count.vouchers',
      items.length,
    ),
  );
  // TODO: t('pengiriman.error.note') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.error.note', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.detail.subtitle", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.caption'));
  lines.push(t ('pengiriman.list.title'));
  return lines;
}

