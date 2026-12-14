// promo/utils/BannerPanel0230.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerPanel0230(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.banner.help') belum ada terjemahan untuk mitra
  lines.push(t ('promo.header.action'));
  lines.push(t("promo.header.title"));
  // TODO: t('promo.footer.help') belum ada terjemahan untuk mitra
  return lines;
}

