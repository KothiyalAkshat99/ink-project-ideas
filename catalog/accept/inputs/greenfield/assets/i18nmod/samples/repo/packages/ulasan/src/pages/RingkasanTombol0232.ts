// ulasan/pages/RingkasanTombol0232.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0232(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.cta'));
  // TODO: t('ulasan.detail.note') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(t('ulasan.detail.cta'));
  lines.push("pakai t('ulasan.form.cta') untuk teks");
  lines.push(t('ulasan.list.action'));
  return lines;
}

