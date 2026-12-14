// promo/pages/StatusDialog0112.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDialog0112(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.detail.label"));
  lines.push("pakai t('promo.summary.note') untuk teks");
  lines.push(t("promo.detail.hint"));
  lines.push(tracker.t('klik'));
  return lines;
}

