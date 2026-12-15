// shared/pages/CatatanDetail0073.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDetail0073(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.detail.title"));
  lines.push(t('shared.detail.caption'));
  lines.push(t('order.status.' + status));
  lines.push(t("shared.error.subtitle", { amount: fmtRp(total) }));
  // TODO: t('shared.form.help') belum ada terjemahan untuk mitra
  lines.push(t('shared.list.cta'));
  lines.push(t('shared.footer.label', { amount: fmtRp(total) }));
  return lines;
}

