// pengiriman/utils/DialogTabel0497.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTabel0497(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pengiriman.form.label'));
  lines.push(t('pengiriman.footer.label'));
  // TODO: t('pengiriman.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.error.title'));
  lines.push(t("pengiriman.list.caption", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.summary.cta'));
  return lines;
}

