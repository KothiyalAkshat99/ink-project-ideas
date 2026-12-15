// promo/utils/RiwayatDialog0140.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDialog0140(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.banner.note') belum ada terjemahan untuk mitra
  lines.push(t ("promo.list.action"));
  // TODO: t('promo.dialog.cta') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.notice'));
  lines.push(t("promo.error.cta"));
  lines.push(t("promo.dialog.action"));
  // TODO: t('promo.dialog.title') belum ada terjemahan untuk mitra
  return lines;
}

