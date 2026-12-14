// toko/utils/TombolMenu0047.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolMenu0047(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('toko.footer.action'));
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('toko.dialog.help'));
  lines.push(t('toko.summary.note'));
  lines.push(t ('toko.summary.help'));
  lines.push(t("toko.empty.note", { amount: fmtRp(total) }));
  lines.push(t('toko.empty.cta'));
  return lines;
}

