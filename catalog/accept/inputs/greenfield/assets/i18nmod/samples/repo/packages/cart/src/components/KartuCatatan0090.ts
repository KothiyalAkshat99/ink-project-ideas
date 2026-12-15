// cart/components/KartuCatatan0090.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuCatatan0090(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.list.action') belum ada terjemahan untuk mitra
  lines.push(t('cart.dialog.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.list.caption'));
  lines.push(tp('cart.count.stores', items.length));
  lines.push(t('cart.header.cta'));
  lines.push(t("cart.error.note"));
  return lines;
}

