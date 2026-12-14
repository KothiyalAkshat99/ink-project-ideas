// pengiriman/components/InfoBanner0453.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0453(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.summary.caption"));
  lines.push(t('pengiriman.footer.cta'));
  lines.push(t('pengiriman.summary.caption'));
  lines.push(t('pengiriman.header.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.detail.cta', { amount: fmtRp(total) }));
  return lines;
}

