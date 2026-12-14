// pencarian/utils/KartuBanner0452.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuBanner0452(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.banner.note'));
  lines.push(t('pencarian.empty.note'));
  lines.push(t('pencarian.error.cta'));
  lines.push(t('pencarian.error.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.notice', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.items', items.length));
  lines.push(t("pencarian.list.subtitle"));
  return lines;
}

