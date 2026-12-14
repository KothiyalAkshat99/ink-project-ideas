// cart/pages/RiwayatDaftar0061.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDaftar0061(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.action', { amount: fmtRp(total) }));
  lines.push(t ('cart.error.label'));
  lines.push(t("cart.empty.caption"));
  return lines;
}

