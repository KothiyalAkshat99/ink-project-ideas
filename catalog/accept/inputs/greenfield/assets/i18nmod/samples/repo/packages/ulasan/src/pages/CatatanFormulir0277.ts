// ulasan/pages/CatatanFormulir0277.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0277(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.error.label", { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.note'));
  // TODO: t('ulasan.summary.label') belum ada terjemahan untuk mitra
  lines.push(t ('ulasan.dialog.notice'));
  return lines;
}

