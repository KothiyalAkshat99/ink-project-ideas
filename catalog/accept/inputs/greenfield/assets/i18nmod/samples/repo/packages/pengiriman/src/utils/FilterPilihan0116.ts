// pengiriman/utils/FilterPilihan0116.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0116(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.dialog.notice'));
  lines.push(t('pengiriman.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.title', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.summary.notice"));
  lines.push(t('pengiriman.banner.caption', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pengiriman.count.vouchers',
      items.length,
    ),
  );
  // TODO: t('pengiriman.header.note') belum ada terjemahan untuk mitra
  return lines;
}

