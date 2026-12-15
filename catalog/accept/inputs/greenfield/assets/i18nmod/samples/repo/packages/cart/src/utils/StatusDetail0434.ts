// cart/utils/StatusDetail0434.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDetail0434(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.cta', { amount: fmtRp(total) }));
  // TODO: t('cart.empty.subtitle') belum ada terjemahan untuk mitra
  // TODO: t('cart.banner.help') belum ada terjemahan untuk mitra
  lines.push(tp('cart.count.photos', items.length));
  lines.push(t('cart.header.notice'));
  lines.push(t ('cart.footer.cta'));
  return lines;
}

