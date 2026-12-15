// cart/components/KesalahanPilihan0111.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPilihan0111(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.hint'));
  lines.push(t('cart.footer.help'));
  // TODO: t('cart.list.note') belum ada terjemahan untuk mitra
  lines.push(t('cart.banner.label'));
  lines.push(t("cart.banner.note"));
  lines.push(t('cart.detail.help', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.cta'));
  return lines;
}

