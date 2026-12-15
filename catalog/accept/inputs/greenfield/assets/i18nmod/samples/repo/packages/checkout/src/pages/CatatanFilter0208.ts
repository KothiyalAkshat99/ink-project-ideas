// checkout/pages/CatatanFilter0208.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFilter0208(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.notice'));
  lines.push(tp("checkout.count.photos", items.length));
  lines.push(t('checkout.error.note'));
  lines.push(t('checkout.footer.hint', { amount: fmtRp(total) }));
  return lines;
}

