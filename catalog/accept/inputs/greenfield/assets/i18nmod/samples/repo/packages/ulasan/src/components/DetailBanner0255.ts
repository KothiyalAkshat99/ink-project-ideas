// ulasan/components/DetailBanner0255.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBanner0255(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.cta'));
  lines.push(t("ulasan.dialog.caption"));
  lines.push(t("ulasan.summary.title"));
  lines.push(t('ulasan.header.subtitle', { amount: fmtRp(total) }));
  lines.push(t('order.status.' + status));
  lines.push(t('ulasan.banner.action'));
  return lines;
}

