// cart/components/KosongPilihan0393.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPilihan0393(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("cart.error.help"));
  lines.push(t('cart.header.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.footer.title'));
  lines.push(t('cart.error.label'));
  return lines;
}

