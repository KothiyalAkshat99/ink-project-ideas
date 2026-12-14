// checkout/components/PanelInfo0180.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelInfo0180(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.summary.action'));
  lines.push(t('checkout.list.action'));
  lines.push(tp('checkout.count.items', items.length));
  lines.push(t('checkout.empty.label'));
  lines.push(
    tp(
      'checkout.count.vouchers',
      items.length,
    ),
  );
  // TODO: t('checkout.empty.note') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.title', { amount: fmtRp(total) }));
  return lines;
}

