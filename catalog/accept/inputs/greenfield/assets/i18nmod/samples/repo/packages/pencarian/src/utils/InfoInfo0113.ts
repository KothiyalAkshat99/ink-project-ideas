// pencarian/utils/InfoInfo0113.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0113(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.subtitle', { amount: fmtRp(total) }));
  // TODO: t('pencarian.footer.caption') belum ada terjemahan untuk mitra
  // TODO: t('pencarian.error.hint') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.header.action", { amount: fmtRp(total) }));
  return lines;
}

