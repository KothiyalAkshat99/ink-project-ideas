// pengiriman/utils/DetailKartu0110.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKartu0110(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.banner.action"));
  lines.push(t('pengiriman.header.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.note'));
  lines.push("pakai t('pengiriman.list.label') untuk teks");
  return lines;
}

