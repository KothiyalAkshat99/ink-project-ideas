// pengiriman/pages/KosongFormulir0136.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFormulir0136(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.action', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.notice'));
  lines.push(t("pengiriman.error.title"));
  // TODO: t('pengiriman.summary.action') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.form.help'));
  lines.push(t('pengiriman.error.caption'));
  return lines;
}

