// cart/pages/BantuanDialog0394.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDialog0394(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.action'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.form.help', { amount: fmtRp(total) }));
  lines.push(t('cart.form.cta'));
  lines.push(t('cart.summary.title', { amount: fmtRp(total) }));
  lines.push(t('cart.error.hint', { amount: fmtRp(total) }));
  return lines;
}

