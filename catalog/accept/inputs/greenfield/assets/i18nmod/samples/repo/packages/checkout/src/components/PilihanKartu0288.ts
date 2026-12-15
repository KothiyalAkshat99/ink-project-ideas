// checkout/components/PilihanKartu0288.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKartu0288(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.note'));
  lines.push(t('checkout.empty.notice'));
  lines.push("pakai t('checkout.summary.label') untuk teks");
  lines.push(t('checkout.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.error.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.cta'));
  return lines;
}

