// checkout/pages/BannerKosong0040.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKosong0040(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.form.label'));
  lines.push("pakai t('checkout.detail.subtitle') untuk teks");
  lines.push(t('checkout.detail.cta'));
  lines.push(t('checkout.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.notice'));
  // TODO: t('checkout.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(t('checkout.list.label', { amount: fmtRp(total) }));
  return lines;
}

