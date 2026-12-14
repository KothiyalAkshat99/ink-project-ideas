// pencarian/pages/TombolInfo0451.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0451(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.header.cta", { amount: fmtRp(total) }));
  lines.push(t("pencarian.detail.label"));
  lines.push(t("pencarian.banner.note"));
  lines.push(t('pencarian.footer.action', { amount: fmtRp(total) }));
  return lines;
}

