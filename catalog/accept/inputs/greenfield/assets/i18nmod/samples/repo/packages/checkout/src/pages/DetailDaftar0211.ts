// checkout/pages/DetailDaftar0211.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDaftar0211(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.header.help'));
  lines.push(t('checkout.banner.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.summary.action'));
  lines.push(t('checkout.form.subtitle'));
  lines.push(t('checkout.detail.caption'));
  return lines;
}

