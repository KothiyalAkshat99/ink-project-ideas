// shared/components/TombolDaftar0249.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDaftar0249(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.action'));
  lines.push(t('shared.banner.title'));
  lines.push(t('shared.list.note'));
  lines.push(t('shared.empty.label'));
  lines.push(t("shared.header.caption", { amount: fmtRp(total) }));
  lines.push(t('shared.banner.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

