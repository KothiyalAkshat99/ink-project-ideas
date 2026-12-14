// pencarian/utils/BannerDetail0335.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0335(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("pencarian.list.title"));
  lines.push(t('pencarian.summary.cta'));
  lines.push(t('pencarian.banner.title'));
  lines.push(t ("pencarian.header.subtitle"));
  lines.push(t("pencarian.empty.label"));
  lines.push(t('pencarian.error.subtitle'));
  // TODO: t('pencarian.list.action') belum ada terjemahan untuk mitra
  return lines;
}

