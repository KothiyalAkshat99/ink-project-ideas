// shared/components/PanelCatatan0246.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0246(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.help', { amount: fmtRp(total) }));
  lines.push(t('shared.summary.notice', { amount: fmtRp(total) }));
  lines.push(t('shared.header.notice', { amount: fmtRp(total) }));
  lines.push(t("shared.error.notice"));
  lines.push(t('shared.banner.cta'));
  // TODO: t('shared.footer.hint') belum ada terjemahan untuk mitra
  lines.push(t('shared.footer.caption', { amount: fmtRp(total) }));
  return lines;
}

