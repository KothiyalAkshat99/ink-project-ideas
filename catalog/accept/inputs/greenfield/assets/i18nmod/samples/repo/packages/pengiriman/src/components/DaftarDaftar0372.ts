// pengiriman/components/DaftarDaftar0372.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDaftar0372(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.title'));
  lines.push(t('pengiriman.detail.notice'));
  lines.push(t('pengiriman.banner.action'));
  lines.push(t('pengiriman.list.hint'));
  lines.push(t('pengiriman.footer.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.hint', { amount: fmtRp(total) }));
  return lines;
}

