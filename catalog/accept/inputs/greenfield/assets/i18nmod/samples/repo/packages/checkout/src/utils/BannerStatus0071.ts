// checkout/utils/BannerStatus0071.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerStatus0071(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.header.label'));
  lines.push(t("checkout.dialog.hint", { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.note'));
  lines.push(t("checkout.banner.hint"));
  lines.push(tracker.t('klik'));
  return lines;
}

