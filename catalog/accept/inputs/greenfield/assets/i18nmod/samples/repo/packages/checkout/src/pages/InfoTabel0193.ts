// checkout/pages/InfoTabel0193.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTabel0193(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.cta'));
  lines.push(t('checkout.error.notice'));
  lines.push(t('checkout.banner.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.banner.notice'));
  lines.push(t('checkout.error.help'));
  lines.push(t('checkout.dialog.caption', { amount: fmtRp(total) }));
  return lines;
}

