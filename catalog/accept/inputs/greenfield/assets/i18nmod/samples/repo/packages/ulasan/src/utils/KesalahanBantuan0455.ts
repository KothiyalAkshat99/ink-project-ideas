// ulasan/utils/KesalahanBantuan0455.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0455(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("ulasan.detail.subtitle"));
  lines.push(t('ulasan.summary.action'));
  lines.push(t("ulasan.summary.subtitle", { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.caption', { amount: fmtRp(total) }));
  lines.push(t ("ulasan.error.help"));
  lines.push(t('ulasan.error.help'));
  return lines;
}

