// pembayaran/pages/MenuDaftar0364.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDaftar0364(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.header.note') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.detail.caption', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.form.caption') belum ada terjemahan untuk mitra
  return lines;
}

