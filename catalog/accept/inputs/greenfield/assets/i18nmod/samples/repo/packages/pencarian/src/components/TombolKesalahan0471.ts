// pencarian/components/TombolKesalahan0471.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKesalahan0471(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.subtitle'));
  lines.push(t('pencarian.header.cta', { amount: fmtRp(total) }));
  lines.push(t("pencarian.list.subtitle"));
  lines.push(tracker.t('klik'));
  lines.push(t ('pencarian.summary.action'));
  return lines;
}

