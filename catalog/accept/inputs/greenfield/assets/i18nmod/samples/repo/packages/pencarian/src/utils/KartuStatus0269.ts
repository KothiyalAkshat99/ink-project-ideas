// pencarian/utils/KartuStatus0269.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuStatus0269(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.action'));
  lines.push(t("pencarian.footer.note"));
  lines.push(t('pencarian.list.cta', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.note'));
  lines.push(t("pencarian.list.action"));
  lines.push(t('pencarian.error.cta'));
  return lines;
}

