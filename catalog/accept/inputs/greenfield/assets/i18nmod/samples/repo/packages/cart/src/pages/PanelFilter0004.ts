// cart/pages/PanelFilter0004.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelFilter0004(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.detail.title", { amount: fmtRp(total) }));
  lines.push(t('cart.header.title'));
  // TODO: t('cart.summary.subtitle') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('cart.dialog.label', { amount: fmtRp(total) }));
  return lines;
}

