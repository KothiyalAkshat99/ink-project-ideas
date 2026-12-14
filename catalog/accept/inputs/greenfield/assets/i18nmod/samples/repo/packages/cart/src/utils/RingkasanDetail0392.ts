// cart/utils/RingkasanDetail0392.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDetail0392(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.label'));
  lines.push(t("cart.detail.title"));
  // TODO: t('cart.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t('cart.header.help'));
  return lines;
}

