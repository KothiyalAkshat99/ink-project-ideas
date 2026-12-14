// checkout/pages/DetailKesalahan0007.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKesalahan0007(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.detail.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.cta', { amount: fmtRp(total) }));
  return lines;
}

