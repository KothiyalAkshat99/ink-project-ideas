// checkout/components/InfoBanner0399.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0399(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.hint'));
  lines.push(t('checkout.form.caption', { amount: fmtRp(total) }));
  lines.push(t('checkout.form.caption'));
  lines.push(t('checkout.footer.hint'));
  lines.push(t('checkout.banner.notice'));
  return lines;
}

