// cart/pages/DaftarKosong0001.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0001(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.error.caption', { amount: fmtRp(total) }));
  // TODO: t('cart.error.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

