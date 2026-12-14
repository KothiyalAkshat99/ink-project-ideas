// pengiriman/utils/MenuBanner0104.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBanner0104(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.caption'));
  lines.push(t ('pengiriman.banner.title'));
  // TODO: t('pengiriman.error.title') belum ada terjemahan untuk mitra
  // TODO: t('pengiriman.empty.note') belum ada terjemahan untuk mitra
  return lines;
}

