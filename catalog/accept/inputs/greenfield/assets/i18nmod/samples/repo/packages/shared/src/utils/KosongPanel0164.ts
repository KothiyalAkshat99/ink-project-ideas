// shared/utils/KosongPanel0164.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0164(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.action', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'shared.count.photos',
      items.length,
    ),
  );
  // TODO: t('shared.dialog.title') belum ada terjemahan untuk mitra
  lines.push(t("shared.form.cta"));
  // TODO: t('shared.summary.notice') belum ada terjemahan untuk mitra
  return lines;
}

