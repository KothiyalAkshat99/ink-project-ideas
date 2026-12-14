// pencarian/components/FilterMenu0150.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterMenu0150(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.summary.caption'));
  // TODO: t('pencarian.footer.notice') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.list.cta'));
  lines.push(t("pencarian.empty.note"));
  lines.push(t('pencarian.banner.note'));
  lines.push(t("pencarian.header.note"));
  return lines;
}

