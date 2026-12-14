// ulasan/pages/BannerDialog0451.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDialog0451(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.label', { amount: fmtRp(total) }));
  lines.push(t('ulasan.list.caption'));
  lines.push(t("ulasan.footer.help"));
  lines.push(t('ulasan.header.title'));
  lines.push(t('ulasan.header.subtitle'));
  return lines;
}

