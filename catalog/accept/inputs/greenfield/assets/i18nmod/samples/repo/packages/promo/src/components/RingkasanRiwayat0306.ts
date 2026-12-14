// promo/components/RingkasanRiwayat0306.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanRiwayat0306(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.cta'));
  lines.push(t('promo.footer.note'));
  // TODO: t('promo.summary.caption') belum ada terjemahan untuk mitra
  return lines;
}

