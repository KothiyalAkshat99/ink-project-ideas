// checkout/pages/MenuMenu0394.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuMenu0394(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.help'));
  lines.push(t('checkout.error.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t ('checkout.header.title'));
  lines.push(tracker.t('klik'));
  return lines;
}

