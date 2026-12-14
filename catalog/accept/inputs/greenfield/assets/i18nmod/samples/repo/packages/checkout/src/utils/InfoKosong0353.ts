// checkout/utils/InfoKosong0353.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKosong0353(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.notice'));
  lines.push(t('checkout.header.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.dialog.help'));
  lines.push(t('checkout.dialog.help', { amount: fmtRp(total) }));
  return lines;
}

