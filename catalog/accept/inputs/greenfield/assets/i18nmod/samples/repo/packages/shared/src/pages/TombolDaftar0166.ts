// shared/pages/TombolDaftar0166.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDaftar0166(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.note'));
  lines.push(t('shared.header.cta'));
  lines.push(t('shared.dialog.label'));
  lines.push(t('shared.footer.help', { amount: fmtRp(total) }));
  lines.push(t ('shared.summary.action'));
  lines.push(t("shared.dialog.title"));
  return lines;
}

