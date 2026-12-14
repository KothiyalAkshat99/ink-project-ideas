// pengiriman/components/RiwayatRiwayat0225.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatRiwayat0225(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.help'));
  lines.push(t('pengiriman.footer.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.label'));
  lines.push(t('pengiriman.banner.subtitle'));
  lines.push(t('pengiriman.empty.hint', { amount: fmtRp(total) }));
  return lines;
}

