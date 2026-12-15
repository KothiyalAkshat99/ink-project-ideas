// shared/components/DetailPanel0129.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPanel0129(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("shared.header.action"));
  lines.push(t('shared.summary.action'));
  lines.push(t("shared.header.hint", { amount: fmtRp(total) }));
  lines.push(t('shared.banner.help'));
  return lines;
}

