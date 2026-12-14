// promo/components/CatatanMenu0339.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanMenu0339(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.list.subtitle"));
  lines.push(t('promo.empty.title'));
  lines.push(t('promo.header.subtitle'));
  lines.push(t('promo.header.subtitle'));
  lines.push(t('promo.banner.subtitle'));
  return lines;
}

