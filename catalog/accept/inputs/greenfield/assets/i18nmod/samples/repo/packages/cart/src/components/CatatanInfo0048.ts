// cart/components/CatatanInfo0048.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanInfo0048(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.cta', { amount: fmtRp(total) }));
  lines.push(t('cart.error.action', { amount: fmtRp(total) }));
  lines.push(t('cart.list.label', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.note'));
  return lines;
}

