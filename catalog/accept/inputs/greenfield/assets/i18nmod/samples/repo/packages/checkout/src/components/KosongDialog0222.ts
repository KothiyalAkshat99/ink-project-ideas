// checkout/components/KosongDialog0222.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDialog0222(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.title'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.dialog.hint'));
  lines.push(t('checkout.dialog.action'));
  lines.push(t('checkout.header.hint'));
  lines.push(t('checkout.banner.action', { amount: fmtRp(total) }));
  return lines;
}

