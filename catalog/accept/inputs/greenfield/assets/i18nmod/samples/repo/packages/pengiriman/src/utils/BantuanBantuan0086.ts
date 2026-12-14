// pengiriman/utils/BantuanBantuan0086.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBantuan0086(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.subtitle', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.banner.title') belum ada terjemahan untuk mitra
  return lines;
}

