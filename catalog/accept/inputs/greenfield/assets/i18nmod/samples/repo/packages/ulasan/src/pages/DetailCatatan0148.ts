// ulasan/pages/DetailCatatan0148.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailCatatan0148(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.hint'));
  // TODO: t('ulasan.form.notice') belum ada terjemahan untuk mitra
  return lines;
}

