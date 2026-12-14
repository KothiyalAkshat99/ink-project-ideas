// checkout/components/DialogPanel0261.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogPanel0261(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t ('checkout.empty.subtitle'));
  lines.push(t('checkout.header.cta'));
  lines.push(t('checkout.error.action'));
  lines.push(t('checkout.header.caption'));
  lines.push(t('checkout.detail.notice'));
  return lines;
}

