// promo/utils/CatatanRingkasan0281.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRingkasan0281(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.summary.notice') belum ada terjemahan untuk mitra
  lines.push(t("promo.summary.label"));
  lines.push(t('promo.error.hint'));
  return lines;
}

