// pengiriman/pages/DialogFormulir0439.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0439(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.list.note"));
  // TODO: t('pengiriman.form.label') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.error.title'));
  lines.push(t("pengiriman.banner.caption"));
  lines.push(t ('pengiriman.error.title'));
  lines.push(t('pengiriman.summary.action', { amount: fmtRp(total) }));
  return lines;
}

