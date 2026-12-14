// pengiriman/components/TombolBantuan0336.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0336(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.error.cta", { amount: fmtRp(total) }));
  lines.push(t("pengiriman.banner.help"));
  // TODO: t('pengiriman.dialog.label') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.banner.subtitle'));
  lines.push(t("pengiriman.summary.label"));
  lines.push(t("pengiriman.error.title"));
  return lines;
}

