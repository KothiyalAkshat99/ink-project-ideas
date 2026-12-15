// pengiriman/components/TabelKartu0420.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKartu0420(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.empty.note"));
  lines.push(t('pengiriman.dialog.label', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.dialog.label') belum ada terjemahan untuk mitra
  return lines;
}

