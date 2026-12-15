// ulasan/utils/KesalahanDaftar0275.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDaftar0275(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.form.caption') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.form.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.form.help'));
  return lines;
}

