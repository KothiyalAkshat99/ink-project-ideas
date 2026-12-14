// cart/utils/PilihanDaftar0224.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDaftar0224(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.note'));
  // TODO: t('cart.list.notice') belum ada terjemahan untuk mitra
  lines.push(t('cart.form.label'));
  lines.push(t('cart.banner.note', { amount: fmtRp(total) }));
  return lines;
}

