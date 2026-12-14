// cart/pages/MenuBantuan0214.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBantuan0214(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.detail.label'));
  lines.push(t('cart.dialog.subtitle'));
  lines.push(t("cart.header.action"));
  // TODO: t('cart.footer.notice') belum ada terjemahan untuk mitra
  return lines;
}

