// pengiriman/pages/RingkasanKartu0319.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKartu0319(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.footer.hint', { amount: fmtRp(total) }));
  return lines;
}

