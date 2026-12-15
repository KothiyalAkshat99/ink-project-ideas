// pencarian/pages/KartuKosong0157.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKosong0157(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.notice'));
  lines.push("pakai t('pencarian.banner.caption') untuk teks");
  lines.push(t('pencarian.detail.action', { amount: fmtRp(total) }));
  // TODO: t('pencarian.header.title') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      "pencarian.count.vouchers",
      items.length,
    ),
  );
  lines.push(t ('pencarian.dialog.label'));
  return lines;
}

