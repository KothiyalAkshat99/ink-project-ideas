// cart/utils/PilihanKartu0482.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKartu0482(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.list.notice') belum ada terjemahan untuk mitra
  lines.push(t('cart.dialog.cta'));
  lines.push(t('cart.empty.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.summary.subtitle') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('cart.footer.caption', { amount: fmtRp(total) }));
  return lines;
}

