// ulasan/utils/KartuRiwayat0392.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRiwayat0392(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.vouchers',
      items.length,
    ),
  );
  lines.push("pakai t('ulasan.header.note') untuk teks");
  lines.push(t('ulasan.detail.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.list.notice'));
  lines.push(t('ulasan.banner.cta'));
  lines.push(t('ulasan.list.cta'));
  return lines;
}

