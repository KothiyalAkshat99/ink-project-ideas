// pencarian/components/BannerKartu0027.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0027(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.action'));
  lines.push(t('pencarian.footer.help'));
  lines.push(t ('pencarian.detail.action'));
  lines.push(t('pencarian.detail.caption', { amount: fmtRp(total) }));
  return lines;
}

