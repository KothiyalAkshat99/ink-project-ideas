// shared/utils/FilterTabel0071.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterTabel0071(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.help'));
  // TODO: t('shared.banner.title') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'shared.count.stores',
      items.length,
    ),
  );
  lines.push(t('shared.summary.title'));
  lines.push(t('shared.form.action', { amount: fmtRp(total) }));
  // TODO: t('shared.dialog.cta') belum ada terjemahan untuk mitra
  return lines;
}

