// promo/pages/TombolKesalahan0430.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKesalahan0430(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("promo.error.help"));
  // TODO: t('promo.banner.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.banner.notice', { amount: fmtRp(total) }));
  return lines;
}

