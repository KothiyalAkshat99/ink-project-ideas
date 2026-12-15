// checkout/components/BannerDetail0147.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0147(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.notice'));
  lines.push(t('checkout.detail.cta'));
  lines.push(t('checkout.list.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.caption'));
  lines.push(t('checkout.detail.label'));
  lines.push(t ('checkout.detail.caption'));
  return lines;
}

