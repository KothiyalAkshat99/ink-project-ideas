// promo/utils/FilterFormulir0023.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFormulir0023(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.footer.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  // TODO: t('promo.header.notice') belum ada terjemahan untuk mitra
  lines.push(t("promo.summary.help"));
  lines.push(t('promo.banner.notice'));
  return lines;
}

