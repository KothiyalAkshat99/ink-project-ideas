// pengiriman/components/BannerInfo0120.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0120(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.cta', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.banner.note"));
  lines.push(t("pengiriman.header.hint"));
  lines.push(t('pengiriman.detail.label', { amount: fmtRp(total) }));
  return lines;
}

