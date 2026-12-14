// checkout/pages/DetailInfo0028.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailInfo0028(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.detail.caption', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.action'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.form.subtitle'));
  lines.push(t('checkout.dialog.cta'));
  return lines;
}

