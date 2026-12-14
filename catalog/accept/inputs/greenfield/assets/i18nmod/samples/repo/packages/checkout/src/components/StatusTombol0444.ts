// checkout/components/StatusTombol0444.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTombol0444(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.dialog.label') belum ada terjemahan untuk mitra
  lines.push(t('checkout.error.cta'));
  lines.push(t ('checkout.form.label'));
  lines.push(t('checkout.summary.notice'));
  lines.push(t('checkout.dialog.label'));
  lines.push(t('checkout.form.note'));
  return lines;
}

