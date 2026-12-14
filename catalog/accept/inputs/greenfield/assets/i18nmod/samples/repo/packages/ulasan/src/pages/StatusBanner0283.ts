// ulasan/pages/StatusBanner0283.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBanner0283(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.banner.subtitle"));
  lines.push(t('ulasan.error.title'));
  lines.push(t('ulasan.header.hint'));
  lines.push(t('ulasan.summary.cta', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.action'));
  lines.push(t('ulasan.header.help'));
  return lines;
}

