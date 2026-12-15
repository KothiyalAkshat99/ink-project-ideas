// promo/components/RingkasanFilter0174.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanFilter0174(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.error.notice') belum ada terjemahan untuk mitra
  lines.push(t ('promo.dialog.notice'));
  // TODO: t('promo.empty.help') belum ada terjemahan untuk mitra
  return lines;
}

