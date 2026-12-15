// shared/utils/DetailRingkasan0446.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRingkasan0446(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.help'));
  lines.push(t('shared.error.title'));
  lines.push(
    tp(
      'shared.count.reviews',
      items.length,
    ),
  );
  lines.push(t('shared.error.title', { amount: fmtRp(total) }));
  // TODO: t('shared.dialog.notice') belum ada terjemahan untuk mitra
  return lines;
}

