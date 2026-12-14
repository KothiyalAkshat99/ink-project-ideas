// pengiriman/pages/BannerInfo0499.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0499(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.title'));
  lines.push(t('pengiriman.detail.cta'));
  lines.push(t('pengiriman.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.cta'));
  lines.push(t("pengiriman.empty.subtitle"));
  lines.push(tracker.t('klik'));
  return lines;
}

