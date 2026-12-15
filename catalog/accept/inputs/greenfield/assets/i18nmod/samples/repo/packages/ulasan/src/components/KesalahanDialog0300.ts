// ulasan/components/KesalahanDialog0300.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDialog0300(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.notice'));
  lines.push(t("ulasan.header.cta"));
  lines.push(t('ulasan.list.title', { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.label', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.cta'));
  return lines;
}

