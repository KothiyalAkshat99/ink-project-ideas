// ulasan/pages/KesalahanDialog0475.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDialog0475(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.notice'));
  lines.push(t("ulasan.empty.caption"));
  // TODO: t('ulasan.list.note') belum ada terjemahan untuk mitra
  lines.push(t ('ulasan.error.label'));
  lines.push(t('ulasan.error.help'));
  return lines;
}

