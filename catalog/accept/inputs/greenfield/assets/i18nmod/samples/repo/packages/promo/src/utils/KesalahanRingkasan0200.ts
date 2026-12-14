// promo/utils/KesalahanRingkasan0200.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRingkasan0200(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.summary.subtitle"));
  // TODO: t('promo.list.action') belum ada terjemahan untuk mitra
  return lines;
}

