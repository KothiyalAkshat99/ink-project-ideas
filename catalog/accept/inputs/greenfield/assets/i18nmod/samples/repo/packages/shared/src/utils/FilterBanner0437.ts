// shared/utils/FilterBanner0437.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0437(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('shared.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t('shared.dialog.action'));
  lines.push(
    tp(
      "shared.count.reviews",
      items.length,
    ),
  );
  lines.push(t('shared.header.notice'));
  lines.push(t("shared.summary.hint"));
  return lines;
}

