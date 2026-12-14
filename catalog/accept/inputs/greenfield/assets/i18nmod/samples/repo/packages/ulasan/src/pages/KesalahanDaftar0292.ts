// ulasan/pages/KesalahanDaftar0292.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDaftar0292(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.footer.hint') untuk teks");
  lines.push(t('ulasan.footer.label', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.banner.cta'));
  lines.push(t('ulasan.banner.note'));
  lines.push("pakai t('ulasan.dialog.action') untuk teks");
  return lines;
}

