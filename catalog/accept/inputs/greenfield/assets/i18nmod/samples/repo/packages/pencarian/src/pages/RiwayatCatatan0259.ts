// pencarian/pages/RiwayatCatatan0259.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatCatatan0259(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.items',
      items.length,
    ),
  );
  lines.push(t("pencarian.summary.caption"));
  // TODO: t('pencarian.banner.caption') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.footer.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

