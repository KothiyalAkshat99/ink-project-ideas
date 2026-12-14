// pengiriman/utils/BannerBanner0236.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBanner0236(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.summary.label"));
  lines.push(t('pengiriman.header.label'));
  lines.push(t ('pengiriman.error.hint'));
  lines.push(t('pengiriman.detail.cta'));
  lines.push(t('pengiriman.footer.action'));
  lines.push(t('pengiriman.footer.caption', { amount: fmtRp(total) }));
  return lines;
}

