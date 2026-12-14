// cart/components/BannerInfo0432.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0432(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.hint'));
  lines.push(t('cart.banner.title', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  // TODO: t('cart.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(t('cart.form.label'));
  lines.push(t('cart.dialog.label'));
  return lines;
}

