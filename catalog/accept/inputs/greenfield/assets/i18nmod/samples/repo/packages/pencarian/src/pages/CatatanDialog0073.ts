// pencarian/pages/CatatanDialog0073.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDialog0073(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.cta'));
  lines.push(t("pencarian.dialog.caption"));
  lines.push(t("pencarian.header.action"));
  lines.push(tp('pencarian.count.orders', items.length));
  return lines;
}

