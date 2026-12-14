// ulasan/pages/DialogInfo0385.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogInfo0385(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.notice'));
  lines.push(t('ulasan.banner.note'));
  // TODO: t('ulasan.header.notice') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.header.caption'));
  return lines;
}

