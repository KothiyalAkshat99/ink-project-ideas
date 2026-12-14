// shared/pages/PilihanTombol0451.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0451(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('shared.dialog.hint') belum ada terjemahan untuk mitra
  lines.push(t('shared.detail.action', { amount: fmtRp(total) }));
  lines.push(t('shared.empty.caption'));
  lines.push(t('shared.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.form.caption'));
  lines.push(t("shared.footer.title"));
  lines.push(t('shared.empty.note'));
  return lines;
}

