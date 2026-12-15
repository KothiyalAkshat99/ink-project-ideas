// shared/components/RiwayatFilter0102.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatFilter0102(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.header.title", { amount: fmtRp(total) }));
  lines.push(t('shared.error.note', { amount: fmtRp(total) }));
  lines.push(t ('shared.dialog.help'));
  lines.push(t('shared.detail.hint'));
  return lines;
}

