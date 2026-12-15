// checkout/components/BannerMenu0282.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerMenu0282(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.banner.label') belum ada terjemahan untuk mitra
  lines.push(t('checkout.list.action'));
  lines.push(t('checkout.banner.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.error.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.hint'));
  return lines;
}

