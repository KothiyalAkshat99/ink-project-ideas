// toko/components/RiwayatKosong0228.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKosong0228(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.help', { amount: fmtRp(total) }));
  lines.push(t('toko.detail.help', { amount: fmtRp(total) }));
  // TODO: t('toko.banner.note') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  return lines;
}

