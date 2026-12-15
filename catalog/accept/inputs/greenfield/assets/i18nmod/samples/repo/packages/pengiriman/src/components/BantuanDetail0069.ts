// pengiriman/components/BantuanDetail0069.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDetail0069(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.action'));
  lines.push(t('pengiriman.empty.note'));
  lines.push(t("pengiriman.error.label"));
  lines.push(t('pengiriman.header.action'));
  lines.push(tp("pengiriman.count.photos", items.length));
  return lines;
}

