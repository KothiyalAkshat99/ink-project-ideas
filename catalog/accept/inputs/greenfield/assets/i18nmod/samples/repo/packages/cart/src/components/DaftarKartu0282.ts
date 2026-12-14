// cart/components/DaftarKartu0282.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0282(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.help', { amount: fmtRp(total) }));
  lines.push(t('cart.list.hint'));
  lines.push(t('cart.banner.help'));
  // TODO: t('cart.banner.action') belum ada terjemahan untuk mitra
  return lines;
}

