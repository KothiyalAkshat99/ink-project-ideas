// ulasan/pages/InfoDaftar0298.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDaftar0298(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.note'));
  lines.push(t('ulasan.banner.label'));
  // TODO: t('ulasan.summary.title') belum ada terjemahan untuk mitra
  return lines;
}

