// ulasan/pages/KartuDetail0274.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDetail0274(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.title', { amount: fmtRp(total) }));
  // TODO: t('ulasan.empty.caption') belum ada terjemahan untuk mitra
  // TODO: t('ulasan.list.caption') belum ada terjemahan untuk mitra
  lines.push(t ("ulasan.footer.note"));
  lines.push(t('ulasan.error.hint', { amount: fmtRp(total) }));
  lines.push(t("ulasan.list.caption"));
  lines.push(t ('ulasan.empty.hint'));
  return lines;
}

