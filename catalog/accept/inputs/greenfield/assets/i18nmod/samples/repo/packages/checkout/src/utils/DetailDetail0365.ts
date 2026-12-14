// checkout/utils/DetailDetail0365.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDetail0365(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.caption'));
  lines.push(t("checkout.list.action", { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.subtitle'));
  lines.push(tracker.t('klik'));
  return lines;
}

