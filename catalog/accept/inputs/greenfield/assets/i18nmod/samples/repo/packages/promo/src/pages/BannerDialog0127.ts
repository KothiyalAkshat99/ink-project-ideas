// promo/pages/BannerDialog0127.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDialog0127(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.label', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.label', { amount: fmtRp(total) }));
  // TODO: t('promo.summary.note') belum ada terjemahan untuk mitra
  return lines;
}

