// ulasan/utils/DaftarRiwayat0317.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarRiwayat0317(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.dialog.action', { amount: fmtRp(total) }));
  // TODO: t('ulasan.error.label') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      "ulasan.count.items",
      items.length,
    ),
  );
  lines.push(t('ulasan.summary.note'));
  return lines;
}

