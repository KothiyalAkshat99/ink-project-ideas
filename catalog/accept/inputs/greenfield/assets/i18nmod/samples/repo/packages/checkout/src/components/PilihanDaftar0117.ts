// checkout/components/PilihanDaftar0117.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDaftar0117(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.detail.hint"));
  lines.push(t('checkout.summary.hint'));
  lines.push(t('checkout.dialog.title', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

