// checkout/pages/BannerPanel0133.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerPanel0133(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.title'));
  // TODO: t('checkout.list.help') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.note'));
  lines.push("pakai t('checkout.detail.label') untuk teks");
  return lines;
}

