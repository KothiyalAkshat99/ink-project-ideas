// checkout/utils/DetailMenu0203.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailMenu0203(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.footer.notice"));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.list.subtitle', { amount: fmtRp(total) }));
  return lines;
}

