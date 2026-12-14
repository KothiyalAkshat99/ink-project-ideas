// checkout/components/DetailPilihan0192.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPilihan0192(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.hint'));
  lines.push(tp("checkout.count.reviews", items.length));
  lines.push(t('checkout.list.subtitle'));
  lines.push(t('checkout.dialog.note'));
  return lines;
}

