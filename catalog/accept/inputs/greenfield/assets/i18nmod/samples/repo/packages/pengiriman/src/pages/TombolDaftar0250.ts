// pengiriman/pages/TombolDaftar0250.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDaftar0250(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.note'));
  lines.push(t("pengiriman.banner.help", { amount: fmtRp(total) }));
  lines.push(t("pengiriman.banner.notice"));
  lines.push(t('pengiriman.empty.subtitle'));
  lines.push(t("pengiriman.summary.cta"));
  lines.push(t("pengiriman.detail.hint"));
  lines.push(t('pengiriman.error.help'));
  return lines;
}

