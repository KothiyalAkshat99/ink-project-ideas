// checkout/components/RingkasanInfo0255.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanInfo0255(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.dialog.action", { amount: fmtRp(total) }));
  lines.push(t('checkout.header.action'));
  lines.push(t('checkout.summary.label', { amount: fmtRp(total) }));
  return lines;
}

