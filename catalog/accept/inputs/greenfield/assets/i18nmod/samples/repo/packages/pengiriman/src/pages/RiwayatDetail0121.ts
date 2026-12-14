// pengiriman/pages/RiwayatDetail0121.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDetail0121(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.action'));
  // TODO: t('pengiriman.banner.notice') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.banner.cta'));
  lines.push(t('pengiriman.list.title'));
  return lines;
}

