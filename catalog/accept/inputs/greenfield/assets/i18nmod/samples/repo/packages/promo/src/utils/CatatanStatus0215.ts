// promo/utils/CatatanStatus0215.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanStatus0215(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.header.hint'));
  lines.push(t('promo.summary.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t("promo.summary.notice"));
  lines.push(t('promo.banner.caption'));
  return lines;
}

