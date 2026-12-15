// pengiriman/utils/TabelRingkasan0182.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRingkasan0182(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("pengiriman.header.notice"));
  lines.push(t("pengiriman.form.note", { amount: fmtRp(total) }));
  return lines;
}

