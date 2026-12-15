// shared/components/PilihanMenu0333.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanMenu0333(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.title'));
  lines.push(t('shared.dialog.caption'));
  lines.push(t("shared.header.label"));
  lines.push(t('shared.list.cta', { amount: fmtRp(total) }));
  return lines;
}

