// pengiriman/pages/InfoRingkasan0103.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRingkasan0103(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.list.help", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pengiriman.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pengiriman.list.notice'));
  lines.push(tp('pengiriman.count.reviews', items.length));
  lines.push(t('pengiriman.header.notice', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.empty.title') belum ada terjemahan untuk mitra
  lines.push(t ('pengiriman.form.note'));
  return lines;
}

