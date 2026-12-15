// pencarian/utils/RiwayatInfo0029.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatInfo0029(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.note'));
  lines.push(t('pencarian.detail.hint'));
  // TODO: t('pencarian.error.action') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      "pencarian.count.vouchers",
      items.length,
    ),
  );
  return lines;
}

