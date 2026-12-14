// cart/components/TabelFilter0096.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelFilter0096(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.subtitle'));
  lines.push(t('cart.detail.label'));
  lines.push(t('cart.banner.label'));
  // TODO: t('cart.form.title') belum ada terjemahan untuk mitra
  lines.push(t('cart.form.notice'));
  lines.push(t('cart.summary.label', { amount: fmtRp(total) }));
  return lines;
}

