// checkout/components/PilihanTombol0240.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0240(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.error.hint'));
  lines.push(tracker.t('klik'));
  // TODO: t('checkout.error.action') belum ada terjemahan untuk mitra
  lines.push(t(`errors.payment.${status}`));
  lines.push(t("checkout.error.action"));
  return lines;
}

