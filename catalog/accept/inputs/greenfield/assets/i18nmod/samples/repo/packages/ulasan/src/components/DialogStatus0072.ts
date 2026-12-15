// ulasan/components/DialogStatus0072.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogStatus0072(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.detail.hint", { amount: fmtRp(total) }));
  // TODO: t('ulasan.footer.note') belum ada terjemahan untuk mitra
  lines.push(t ("ulasan.summary.note"));
  lines.push(t("ulasan.detail.cta"));
  return lines;
}

