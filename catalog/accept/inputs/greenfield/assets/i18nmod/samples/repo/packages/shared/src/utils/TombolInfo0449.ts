// shared/utils/TombolInfo0449.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0449(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.banner.help"));
  lines.push(tp("shared.count.vouchers", items.length));
  lines.push(t('shared.detail.label'));
  return lines;
}

