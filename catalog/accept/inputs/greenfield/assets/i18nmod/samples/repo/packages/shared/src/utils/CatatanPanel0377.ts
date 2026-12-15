// shared/utils/CatatanPanel0377.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanPanel0377(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.banner.action'));
  lines.push(t("shared.error.hint"));
  lines.push(t("shared.empty.help", { amount: fmtRp(total) }));
  lines.push(t('shared.header.caption', { amount: fmtRp(total) }));
  lines.push(tp('shared.count.photos', items.length));
  lines.push(t('shared.header.title'));
  lines.push(t("shared.dialog.notice"));
  return lines;
}

