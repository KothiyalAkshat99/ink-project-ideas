// ulasan/components/RiwayatPilihan0468.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPilihan0468(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.list.caption') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.error.label', { amount: fmtRp(total) }));
  lines.push(t('ulasan.banner.cta', { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.label'));
  return lines;
}

