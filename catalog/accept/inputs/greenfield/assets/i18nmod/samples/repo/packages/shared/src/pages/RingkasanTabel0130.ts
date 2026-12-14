// shared/pages/RingkasanTabel0130.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0130(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('shared.footer.note') belum ada terjemahan untuk mitra
  lines.push(t('shared.error.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.dialog.help'));
  // TODO: t('shared.dialog.subtitle') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'shared.count.reviews',
      items.length,
    ),
  );
  return lines;
}

